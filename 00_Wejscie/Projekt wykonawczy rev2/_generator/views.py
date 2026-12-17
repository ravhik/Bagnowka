# -*- coding: utf-8 -*-
"""E14 — widoki rozdzielnic (rev2): jeden arkusz na rozdzielnicę, zasada „1 rząd = 1 grupa”.

Kolejność rzędów: wejście (rozłącznik, SPD, pomiar) → grupy B1 → B2 (za K-B2) → N → moduły wykonawcze
→ (przegroda) automatyka SELV 24 V. Na końcu każdego rzędu rezerwa ≥ 20 %. Aparaty numerowane pozycją
„rząd.miejsce”, opis poziomy; pod widokiem tabela: poz. · aparat · parametry · obwód · odbiór.
Kolor ramki rzędu wg szyny (B1, B2, N, SELV) — jak szyny na E10/E11.
"""
import json
import math
import re

import bglib as L
from bglib import Sheet, text, line, rect, SPEC

CIRC = {c["id"]: c for c in SPEC["circuits"]}
CIRC1 = {c["id"]: c for c in L.SPEC1["circuits"]}
KZN = {d["circuit"]: d for d in SPEC.get("devices", {}).get("K-ZN", [])}
RED = L.REV_COLOR
NMOD = 24
MW = 8.8          # szerokość modułu na rysunku [mm]
RH = 11.6         # wysokość rzędu
GAP = 0.8         # odstęp między rzędami
XT = 22.0         # kolumna tytułów rzędów
XR = 88.0         # początek szyny DIN
XE = XR + NMOD * MW
TH = 1.45         # tekst tabeli
TLH = 2.35        # wysokość wiersza tabeli


class Dev:
    def __init__(self, short, mods, aparat, params, circ="—", load="", bus=None, rev2=False):
        self.short, self.mods, self.aparat, self.params = short, mods, aparat, params
        self.circ, self.load, self.bus, self.rev2 = circ, load, bus, rev2


def chg(cid):
    c, c1 = CIRC.get(cid), CIRC1.get(cid)
    if c is None:
        return False
    return c1 is None or c.get("rev2") or c["prot"] != c1["prot"] or c["load"] != c1["load"]


def load_of(cid):
    return CIRC[cid]["load"]


def circ_devs(cid):
    c = CIRC[cid]
    p, r = c["prot"], c["rcd"]
    rv = chg(cid)
    out = []
    m = re.match(r"RCD 4P (\d+) A (?:typ )?(A|B) (\d+) mA", r)
    if m:
        out.append(Dev(f"RCD {m.group(1)}A {m.group(2)}", 4, "RCD 4P",
                       f"{m.group(1)} A, {m.group(3)} mA, typ {m.group(2)}", cid, load_of(cid), rev2=False))
    if p.startswith("RCBO"):
        out.append(Dev(p[5:], 2, "RCBO 1P+N", f"{p[5:]}, 30 mA, typ A", cid, load_of(cid), rev2=rv))
    elif p.startswith("—"):
        out.append(Dev("rez. W9", 8, "rezerwa miejsca", "8 mod.: MCB 3P + RCD 4P typ B", cid, load_of(cid), rev2=rv))
    elif "3P" in p:
        out.append(Dev(p, 3, "MCB 3P", p.replace(" 3P", ""), cid, load_of(cid), rev2=rv))
    else:
        out.append(Dev(p, 1, "MCB 1P", p, cid, load_of(cid), rev2=rv))
    if cid in KZN:
        k = KZN[cid]
        out.append(Dev(k["id"], 2, "stycznik 4P 25 A AC-1", f"cewka 24 V DC ← {k['do']}", cid,
                       f"zrzut N: {k['odbior']} (kolejność {k['prio']}.) [rev2]", rev2=True))
    return out


def group_rcd(name, cids, desc="40 A, 30 mA, typ A"):
    return Dev(f"RCD {name}", 4, "RCD 4P", desc, name, "grupa: " + ", ".join(cids))


def group(name, cids):
    d = [group_rcd(name, cids)]
    for c in cids:
        d += [x for x in circ_devs(c) if x.aparat != "RCD 4P"]
    return d


def many(cids):
    out = []
    for c in cids:
        out += circ_devs(c)
    return out


def D(short, mods, aparat, params, circ="—", load="", rev2=False):
    return Dev(short, mods, aparat, params, circ, load, rev2=rev2)


PS = lambda b, q: [D("PS24", 4, "zasilacz 24 V DC", "230 V / 24 V DC 10 A", q, f"zasilanie SELV {b} (wejście 230 V z {q})"),
                   D("DC-UPS", 3, "moduł DC-UPS", "2 × 12 V 7 Ah (półka)", "—", "podtrzymanie 24 V"),
                   D("F 24V", 4, "bezpieczniki elektroniczne", "4 tory 24 V", "—", "F1 moduły, F2 SW-DIN, F3 pole, F4 cewki")]


def boards():
    B = {}
    # ------------------------------------------------------------------ RG-E
    B["RG-E"] = dict(
        code="E14.1", title="Widok rozdzielnicy RG-E (garaż 1.15) — rozmieszczenie aparatów",
        dims="1000 × 1650 × 250", dims1="1000 × 1650 × 250", fields=1, rows1=9, lz=0,
        rows=[
            ("wejście", "WLZ C308: rozłącznik QS-G, pomiar LM01, SPD T1+T2", "N", [
                D("QS-G", 4, "rozłącznik 4P", "63 A, cewka wybijakowa Y1", "—", "rozłącznik główny RG-E (WLZ C308 YKY 5×16)"),
                D("Y1", 1, "wyzwalacz wybijakowy", "do QS-G, z przycisku PWP", "—", "przeciwpożarowy wyłącznik prądu"),
                D("LM01", 4, "licznik energii 3F", "Modbus, kl. 1, CT 100/5 A", "—", "moc przyłącza 22 kW: DLB W8 i zrzuty N K-ZN1…3 [rev2]", True),
                D("SPD T1+T2", 8, "ogranicznik przepięć 4P", "T1+T2, Iimp 12,5 kA, Up ≤ 1,5 kV", "—", "ochrona przepięciowa RG-E")]),
            ("źródła · sieć", "falownik W10 (GRID) i bypass serwisowy → QS-B2", "N", [
                D("RCD 300mA", 4, "RCD 4P", "40 A, 300 mA, typ A, S (jeśli wymaga DTR)", "RG-Q19", load_of("RG-Q19")),
                *[x for x in circ_devs("RG-Q19")],
                *circ_devs("RG-Q20"),
                D("QS-B2", 6, "przełącznik I-0-II 4P", "63 A", "—", "I: bypass sieć (RG-Q20), II: agregat (RG-Q21) — AGR + QS-B2 do potwierdzenia przez inwestora [rev2]", True)]),
            ("źródła · B1", "agregat AGR, wyjście EPS falownika, przełącznik QS-B1, pomiar szyny B1", "B1", [
                *circ_devs("RG-Q21"),
                *circ_devs("RG-Q22"),
                D("Y2", 1, "wyzwalacz wzrostowy", "do RG-Q22, z przycisku PWP", "RG-Q22", "odłączenie toru EPS przy PWP"),
                D("QS-B1", 6, "przełącznik I-0-II 4P", "63 A, N wyprzedzający", "—", "I: EPS falownika (RG-Q22), II: tor QS-B2 → szyna B1"),
                D("LM-B", 4, "licznik energii 3F", "Modbus", "—", "pomiar szyny B1")]),
            ("B1", "sprężarka PC W5, zasilanie R-AUT (B1), RPral, RP1", "B1", many(["RG-Q31", "RG-Q32", "RG-Q33", "RG-Q34"])),
            ("B1 · RCBO", "RACK, SATEL, PS24-RG, garaż, bramy, furtka, OG1", "B1",
             many([f"RG-Q{n}" for n in range(35, 43)])),
            ("N", "R-AUT sekcja N, RP1 sekcja N (sauna, K-ZN1), wallbox W8", "N", many(["RG-Q01", "RG-Q02", "RG-Q03"])),
            ("N", "rezerwa wallboxa W9, grzałka PC W6 (K-ZN2)", "N", many(["RG-Q04", "RG-Q05"])),
            ("N", "jacuzzi JAC (K-ZN3), pergola W19", "N", many(["RG-Q06", "RG-Q07"])),
            ("N", "gniazdo CEE W12, teren: GN48, robot, pompy, OG2/OG3", "N", many(["RG-Q15", "RG-Q08", "RG-Q09", "RG-Q10", "RG-Q11", "RG-Q12"])),
            ("N · RCBO", "gniazda ŚW, GZ, garaż, grzanie rynien, nawadnianie", "N", many(["RG-Q13", "RG-Q14", "RG-Q16", "RG-Q17", "RG-Q18"])),
        ],
        note="Szyny N i B1 rozdzielone przegrodą; miejsce RG-Q04 (W9) zarezerwowane; styczniki zrzutu K-ZN1…K-ZN3 za MCB RG-Q02/Q05/Q06 [rev2].")
    # ------------------------------------------------------------------ RG-A
    B["RG-A"] = dict(
        code="E14.2", title="Widok rozdzielnicy RG-A (garaż 1.15) — automatyka",
        dims="750 × 1100 × 200", dims1="750 × 1100 × 200", fields=1, rows1=6, lz=200,
        rows=[
            ("moduły", "IO1 — wyjścia 230 V: Gr, OG1, EL, bramy (B1); OG2/OG3, ŚW, RS-D2 (N); TR-NAW (N)", "B1", [
                D("M-IO IO1", 12, "moduł M-IO", "24 DI / 16 DO 16 A", "—", "RG/IO1: oświetlenie garażu i terenu, bramy, furtka, rynny"),
                Dev("TR-NAW", 4, "transformator", "230 V / 24 V AC", "RG-Q18", "zawory nawadniania NAW1–8 (przez IO3)", bus="N")]),
            ("SELV", "zasilanie 24 V, linia ZRZUT, bramka Modbus", "SELV", PS("RG-A", "RG-Q37") + [
                D("K-ZRZUT", 1, "przekaźnik", "24 V DC", "—", "linia ZRZUT 24 V → K-B2 RPral, RP1"),
                D("GW-RG", 2, "bramka RS-485/TCP", "Modbus RTU ↔ TCP", "—", "LM01, W10, W8 (DLB), LM-B")]),
            ("SELV", "IO2 — sygnały źródeł, ZRZUT, EVU, SG, W8-EN, zrzuty K-ZN [rev2]", "SELV", [
                D("M-IO IO2", 12, "moduł M-IO", "24 DI / 16 DO", "—", "RG/IO2: DO01–DO09 (DO07–DO09 K-ZN1…K-ZN3 [rev2]), DI01–DI07", True),
                D("SW-DIN", 4, "switch DIN", "PoE, VLAN 30", "—", "sieć modułów RG-A")]),
            ("SELV", "IO3 — nawadnianie 24 V AC, DOL, DZ-P; ochrona linii sygnałowych", "SELV", [
                D("M-IO IO3", 12, "moduł M-IO", "24 DI / 16 DO", "—", "RG/IO3: NAW1–8, DOL, DZ-P, wodomierz"),
                D("SPD-ETH ×5", 5, "SPD linii sygnałowych", "5 × RJ45 / para", "—", "kable terenu (kamery, furtka, czujniki)")]),
        ],
        note="Akumulatory DC-UPS na półce w dolnej części obudowy; RG-A zasilana z RG-Q37 (B1).")
    # ------------------------------------------------------------------ R-AUT
    B["R-AUT"] = dict(
        code="E14.3", title="Widok rozdzielnicy R-AUT (1.14) — sekcje B1 i N",
        dims="1100 × 1450 × 250", dims1="900 × 1450 × 250", fields=2, rows1=8, lz=300,
        rows=[
            ("wejście", "rozłączniki sekcji: QS-RA-B1 (z RG-Q32), QS-RA-N (z RG-Q01)", "B1", [
                D("QS-RA-B1", 4, "rozłącznik 4P", "63 A", "—", "wejście sekcji B1 (C450 YDY 5×10)"),
                Dev("QS-RA-N", 4, "rozłącznik 4P", "63 A", "—", "wejście sekcji N (C449 YDY 5×10)", bus="N")]),
            ("RA1", "oświetlenie 1.09/1.10 (S1, S2, J1, LZ-S, LZ-J), blat kuchni, gniazdo serwisowe", "B1",
             group("RA1", ["RA-Q01", "RA-Q09", "RA-Q12"])),
            ("RA2", "oświetlenie kuchni i 1.11–1.14, gniazda salonu i RTV", "B1", group("RA2", ["RA-Q02", "RA-Q04", "RA-Q05"])),
            ("RA3", "LZ2 (LED grupy A), napędy N5–N8, pompka CWU + zmiękczacz", "B1", group("RA3", ["RA-Q03", "RA-Q06", "RA-Q11"])),
            ("B1 · RCBO", "lodówka, zamrażarka, PC-AUT + LS01, PS24-RA", "B1", many(["RA-Q07", "RA-Q08", "RA-Q10", "RA-Q13"])),
            ("N", "płyta indukcyjna W4 (własny RCD)", "N", many(["RA-Q21"])),
            ("RA-N1", "piekarnik, zmywarka, blat kuchni", "N", group("RA-N1", ["RA-Q22", "RA-Q23", "RA-Q24"])),
            ("RA-N2", "okap GN22 (K-OK), spiżarnia, gniazdo śluzy", "N",
             group("RA-N2", ["RA-Q25"]) [:2] + [D("K-OK", 2, "stycznik 1P 20 A", "cewka 24 V DC, TK01 NC", "RA-Q25", "blokada okapu przy pracy kominka")]
             + [x for c in ["RA-Q26", "RA-Q27", "RA-Q28"] for x in circ_devs(c)]),
            ("moduły", "IO1, ściemniacze DIM1/DIM2 — wyjścia 230 V obwodów RA1–RA3", "B1", [
                D("M-IO IO1", 12, "moduł M-IO", "24 DI / 16 DO 16 A", "—", "R-AUT/IO1: oświetlenie, LZ-S/LZ-J, napędy"),
                D("DIM1", 2, "ściemniacz 2×200 W", "TE", "RA-Q01", "S1, S2"), D("DIM2", 2, "ściemniacz 2×200 W", "TE", "RA-Q01", "J1")]),
            ("moduły", "IO2 — wyjścia 230 V, wejścia przycisków i czujników", "B1", [
                D("M-IO IO2", 12, "moduł M-IO", "24 DI / 16 DO 16 A", "—", "R-AUT/IO2: wyjścia i wejścia wg E12.5")]),
            ("SELV", "zasilanie 24 V, PWM1, bramka Modbus", "SELV", [
                D("PWM1", 9, "moduł M-PWM", "8 × CH 24 V / 8 × IN", "—", "LED grupy A/C parteru"),
                D("PS24", 4, "zasilacz 24 V DC", "230 V / 24 V DC 10 A", "RA-Q13", "zasilanie SELV R-AUT"),
                D("F 24V", 4, "bezpieczniki elektroniczne", "4 tory 24 V", "—", "F1 moduły, F2 SW-DIN, F3 pole, F4 cewki"),
                D("GW-RA", 2, "bramka RS-485/TCP", "Modbus RTU ↔ TCP", "—", "PC, rekuperator, czujniki Modbus")]),
            ("SELV", "PWM2, DC-UPS, switch, ochrona linii sygnałowych", "SELV", [
                D("PWM2", 9, "moduł M-PWM", "8 × CH 24 V / 8 × IN", "—", "LED grupy A/C parteru"),
                D("DC-UPS", 3, "moduł DC-UPS", "2 × 12 V 7 Ah (półka)", "—", "podtrzymanie 24 V"),
                D("SW-DIN", 4, "switch DIN", "PoE, VLAN 30", "—", "sieć modułów R-AUT"),
                D("SPD-ETH", 3, "SPD linii sygnałowych", "3 × RJ45", "—", "kable zewnętrzne")]),
        ],
        note="Przedział LZ2 (zasilacze J3, Ku3 2 × 60 W) na płycie montażowej; LZ-S, LZ-J — do potwierdzenia przez inwestora [rev2].")
    # ------------------------------------------------------------------ RPral
    B["RPral"] = dict(
        code="E14.4", title="Widok rozdzielnicy RPral (1.03)",
        dims="900 × 2000 × 250", dims1="900 × 1450 × 120", fields=1, rows1=8, lz=300,
        rows=[
            ("wejście", "z RG-Q33 (C020 YDY 5×6): rozłącznik QS-RPral, SPD T2", "B1", [
                D("QS-RPral", 4, "rozłącznik 4P", "63 A", "—", "wejście RPral (C020 YDY 5×6, 18 m)"),
                D("SPD T2", 4, "ogranicznik przepięć 4P", "T2, Up ≤ 1,5 kV", "—", "ochrona przepięciowa RPral")]),
            ("P1", "oświetlenie 1.01–1.04, łazienka, sypialnia, garderoba", "B1", group("P1", ["RPral-Q01", "RPral-Q10", "RPral-Q11", "RPral-Q13"])),
            ("P2", "LZ1 (LED grupy A, G3 [rev2]), gniazda GN1/GN2, gabinet, RTV", "B1", group("P2", ["RPral-Q02", "RPral-Q04", "RPral-Q08", "RPral-Q12"])),
            ("P3", "oświetlenie 1.05–1.08, pralnia, napędy N1–N4 (N10 usunięty [rev2])", "B1", group("P3", ["RPral-Q03", "RPral-Q07", "RPral-Q09"])),
            ("B1 · RCBO", "listwa CO LS02, PS24-RPral", "B1", many(["RPral-Q15", "RPral-Q16"])),
            ("B2", "za stycznikiem K-B2: pralka, suszarka, klimatyzacja AC-Z", "B2",
             [D("K-B2", 3, "stycznik 4P 40 A", "cewka 24 V DC, linia ZRZUT", "—", "szyna B2 — zrzut przy pracy wyspowej")] + many(["RPral-Q05", "RPral-Q06", "RPral-Q14"])),
            ("moduły", "IO1, ściemniacz DIM1 — wyjścia 230 V obwodów P1–P3", "B1", [
                D("M-IO IO1", 12, "moduł M-IO", "24 DI / 16 DO 16 A", "—", "RPral/IO1 wg E12.7"),
                D("DIM1", 2, "ściemniacz 2×200 W", "TE", "RPral-Q03", "oprawy ściemniane strefy prywatnej")]),
            ("moduły", "IO2 — m.in. Ł2 LED lustra DO02, mata W1 DO10 [rev2]", "B1", [
                D("M-IO IO2", 12, "moduł M-IO", "24 DI / 16 DO 16 A", "—", "RPral/IO2 wg E12.7 (DO02 Ł2, DO10 W1 [rev2])", True)]),
            ("moduły", "IO3 — napędy N1–N4 (DO09–DO10 wolne po N10 [rev2])", "B1", [
                D("M-IO IO3", 12, "moduł M-IO", "24 DI / 16 DO 16 A", "—", "RPral/IO3 wg E12.8 (DO09–DO10 zwolnione [rev2])", True)]),
            ("SELV", "zasilanie 24 V, switch, bramka Modbus", "SELV", PS("RPral", "RPral-Q16") + [
                D("SW-DIN", 4, "switch DIN", "PoE, VLAN 30", "—", "sieć modułów RPral"),
                D("GW", 2, "bramka RS-485/TCP", "Modbus RTU ↔ TCP", "—", "czujniki klimatu, LS02")]),
            ("SELV", "moduły PWM (LED grupy A; G3 → PWM2.CH5 [rev2])", "SELV", [
                D("PWM1", 9, "moduł M-PWM", "8 × CH 24 V / 8 × IN", "—", "LED grupy A strefy prywatnej"),
                D("PWM2", 9, "moduł M-PWM", "8 × CH 24 V / 8 × IN", "—", "CH5 G3, IN6 KL3.k4, IN7 KL4.k2 [rev2]", True)]),
        ],
        note="Przedział LZ1 (zasilacze K2, Ł3, SM4, WC2, G3 [rev2]) na płycie montażowej; obudowa z wentylacją.")
    # ------------------------------------------------------------------ RP1
    B["RP1"] = dict(
        code="E14.5", title="Widok rozdzielnicy RP1 (2.07)",
        dims="1100 × 1300 × 120", dims1="900 × 1300 × 120", fields=2, rows1=7, lz=300,
        rows=[
            ("wejście", "z RG-Q34 (C188 YDY 5×10): rozłącznik QS-RP1, SPD T2", "B1", [
                D("QS-RP1", 4, "rozłącznik 4P", "63 A", "—", "wejście RP1 (C188 YDY 5×10, 20 m)"),
                D("SPD T2", 4, "ogranicznik przepięć 4P", "T2, Up ≤ 1,5 kV", "—", "ochrona przepięciowa RP1")]),
            ("R1", "oświetlenie 2.01–2.03, pokoje 2.04 i 2.05, siłownia", "B1", group("R1", ["RP1-Q01", "RP1-Q07", "RP1-Q08", "RP1-Q09"])),
            ("R2", "LZ3 (LED grupy A), hol i magazynek", "B1", group("R2", ["RP1-Q02", "RP1-Q04"])),
            ("R3", "oświetlenie 2.04–2.07 + PDLC, pokój 2.02, łazienka 2.03", "B1", group("R3", ["RP1-Q03", "RP1-Q05", "RP1-Q06"])),
            ("B1 · RCBO", "rekuperator, PS24-RP1, listwa CO LS03", "B1", many(["RP1-Q10", "RP1-Q11", "RP1-Q12"])),
            ("B2", "za stycznikiem K-B2: grzejnik łazienki W14, bieżnia", "B2",
             [D("K-B2", 3, "stycznik 4P 40 A", "cewka 24 V DC, linia ZRZUT", "—", "szyna B2 — zrzut przy pracy wyspowej")] + many(["RP1-Q13", "RP1-Q14"])),
            ("N", "sekcja N sauny: z RG-Q02 (C20 3P + K-ZN1 w RG-E [rev2])", "N",
             [D("QS-RP1-N", 4, "rozłącznik 4P", "40 A", "—", "wejście sekcji N (C451 YDY 5×4)")] + many(["RP1-Q21"])),
            ("moduły", "IO1 — m.in. ŁP2.03.04 LED lustra DO07, mata W13 DO10 [rev2]", "B1", [
                D("M-IO IO1", 12, "moduł M-IO", "24 DI / 16 DO 16 A", "—", "RP1/IO1 wg E12.10 (DO07 ŁP2.03.04, DO10 W13 [rev2])", True)]),
            ("moduły", "IO2 — wyjścia 230 V, wejścia przycisków i czujników", "B1", [
                D("M-IO IO2", 12, "moduł M-IO", "24 DI / 16 DO 16 A", "—", "RP1/IO2 wg E12.10")]),
            ("SELV", "zasilanie 24 V, switch, bramka Modbus", "SELV", PS("RP1", "RP1-Q11") + [
                D("SW-DIN", 4, "switch DIN", "PoE, VLAN 30", "—", "sieć modułów RP1"),
                D("GW", 2, "bramka RS-485/TCP", "Modbus RTU ↔ TCP", "—", "czujniki klimatu, LS03, rekuperator")]),
            ("SELV", "moduły PWM (LED grupy A piętra)", "SELV", [
                D("PWM1", 9, "moduł M-PWM", "8 × CH 24 V / 8 × IN", "—", "LED grupy A piętra"),
                D("PWM2", 9, "moduł M-PWM", "8 × CH 24 V / 8 × IN", "—", "LED grupy A piętra")]),
        ],
        note="Przedział LZ3 (zasilacze ŁP2.03.05, P2.02.2, P2.04.2, Si2) na płycie montażowej.")
    return B


def draw_view(msp, bd):
    """Rysuje rzędy; zwraca (y_dół_widoku, lista wierszy tabeli, statystyki)."""
    y = 262.0
    table = []
    stats = []
    prev_selv = False
    for ri, (grp, desc, bus, devs) in enumerate(bd["rows"], start=1):
        for d in devs:
            d.bus = d.bus or bus
        is_selv = bus == "SELV"
        if is_selv and not prev_selv:
            # przegroda między częścią 230/400 V a automatyką SELV
            y -= 4.2
            line(msp, (XT, y + 2.0), (XE + 2, y + 2.0), "S-RAMKI", lineweight=50, color=L.BUS_COL["SELV"])
            text(msp, "przegroda — poniżej automatyka SELV 24 V", (XR + 2.0, y + 2.6), 1.3, "S-OPISY", "OPIS-WB",
                 color=L.BUS_COL["SELV"])
            y -= 0.6
        prev_selv = is_selv
        yt, yb = y, y - RH
        used = sum(d.mods for d in devs)
        free = NMOD - used
        stats.append((ri, used, free))
        if free < 0.2 * NMOD - 1e-6:
            print(f"  !! {bd['code']} rząd {ri}: rezerwa {free} mod. < 20 %")
        # ramka rzędu w kolorze szyny
        rect(msp, XT, yb, XE + 2, yt, "S-RAMKI", color=L.BUS_COL[bus], lineweight=35, linetype="CONTINUOUS")
        title = f"Rząd {ri} · {grp}"
        text(msp, title, (XT + 1.4, yt - 2.9), 1.75, "S-OPISY", "OPIS-WB", color=L.BUS_COL[bus])
        dl = L.wrap(desc, 1.35, XR - XT - 4.5, "OPIS-W")
        if len(dl) > 3:
            print(f"  !! {bd['code']} rząd {ri}: opis > 3 wiersze: {desc}")
        for k, s in enumerate(dl[:3]):
            text(msp, s, (XT + 1.4, yt - 5.2 - k * 2.0), 1.35, "S-OPISY", "OPIS-W", color=RED if "[rev2]" in s else None)
        # szyna DIN pod aparatami
        rb1, rb2 = yb + 1.0, yb + 2.0
        rect(msp, XR - 1.0, rb1, XE + 1.0, rb2, "S-APARATY", color=8)
        hh = msp.add_hatch(color=8, dxfattribs={"layer": "S-APARATY"})
        hh.paths.add_polyline_path([(XR - 1.0, rb1), (XE + 1.0, rb1), (XE + 1.0, rb2), (XR - 1.0, rb2)], is_closed=True)
        hh.set_pattern_fill("ANSI31", scale=0.25)
        bt, bbm = yt - 1.0, rb2 + 0.4
        x = XR
        run_start, run_bus = XR, None
        runs = []
        for k, d in enumerate(devs, start=1):
            w = d.mods * MW
            pos = f"{ri}.{k}"
            col = RED if d.rev2 else None
            rect(msp, x, bbm, x + w, bt, "S-APARATY", **({"color": RED} if d.rev2 else {}))
            text(msp, pos, (x + w / 2, bt - 2.0), 1.5, "S-OPISY", "OPIS-WB", "MIDDLE_CENTER", color=col)
            sh = d.short
            hs = 1.3
            while L.text_width(sh, hs, "OPIS-W") > w - 0.8 and hs > 1.0:
                hs -= 0.05
            if L.text_width(sh, hs, "OPIS-W") > w - 0.8:
                sh = ""
            if sh:
                text(msp, sh, (x + w / 2, bt - 4.7), hs, "S-OPISY", "OPIS-W", "MIDDLE_CENTER", color=col)
            table.append((pos, d))
            if d.bus != run_bus:
                if run_bus is not None:
                    runs.append((run_start, x, run_bus))
                run_start, run_bus = x, d.bus
            x += w
        runs.append((run_start, x, run_bus))
        for xa, xb, rbus in runs:
            if rbus != bus:  # odcinek innej szyny w rzędzie
                rect(msp, xa - 0.4, bbm - 0.4, xb + 0.4, bt + 0.4, "S-RAMKI", color=L.BUS_COL[rbus], lineweight=35,
                     linetype="CONTINUOUS")
        if free > 0:
            rect(msp, x, bbm, XE, bt, "S-RAMKI", color=8)
            lab = f"rezerwa {free} mod. ({round(100 * free / NMOD)} %)"
            if L.text_width(lab, 1.3, "OPIS-W") < XE - x - 1:
                text(msp, lab, ((x + XE) / 2, (bbm + bt) / 2), 1.3, "S-OPISY", "OPIS-W", "MIDDLE_CENTER", color=8)
            else:
                text(msp, f"rez. {free}", ((x + XE) / 2, (bbm + bt) / 2), 1.2, "S-OPISY", "OPIS-W", "MIDDLE_CENTER", color=8)
        y = yb - GAP
    return y, table, stats


TCOLS1 = [("poz.", 10), ("aparat", 31), ("parametry", 42), ("obwód", 19), ("odbiór", 104)]
TCOLS2 = [("poz.", 10), ("aparat", 29), ("parametry", 38), ("obwód", 19), ("odbiór", 82)]


def draw_table(msp, table, y_top, y_top2, code):
    """Tabela pod widokiem: kolumna 1 (lewa, do tabelki rysunkowej) i kolumna 2 (nad tabelką rysunkową)."""
    cols = [(22.0, y_top, 13.0, TCOLS1), (232.0, y_top2, 76.0, TCOLS2)]
    ci = 0

    def header(x, y, tc):
        xx = x
        for name, w in tc:
            text(msp, name, (xx + 0.8, y - 2.0), 1.55, "S-TABELA", "OPIS-WB")
            xx += w
        line(msp, (x, y - 2.9), (x + sum(w for _, w in tc), y - 2.9), "S-TABELA")
        return y - 3.4
    x, y, ymin, tc = cols[0]
    text(msp, "Zestawienie aparatów", (x, y + 1.2), 1.9, "S-OPISY", "OPIS-B")
    y = header(x, y - 1.0, tc)
    for pos, d in table:
        vals = [pos, d.aparat, d.params, d.circ, d.load]
        wrapped = [L.wrap(v, TH, w - 1.4, "OPIS-W") or [""] for v, (_, w) in zip(vals, tc)]
        n = max(len(v) for v in wrapped)
        if y - n * TLH < ymin:
            ci += 1
            if ci >= len(cols):
                print("  !! tabela nie mieści się:", code)
                return False
            x, y, ymin, tc = cols[ci]
            y = header(x, y, tc)
            wrapped = [L.wrap(v, TH, w - 1.4, "OPIS-W") or [""] for v, (_, w) in zip(vals, tc)]
            n = max(len(v) for v in wrapped)
        col = RED if d.rev2 or "[rev2]" in d.load else None
        xx = x
        for (name, w), lines_ in zip(tc, wrapped):
            for i, s in enumerate(lines_):
                text(msp, s, (xx + 0.8, y - (i + 1) * TLH + 0.55), TH, "S-TABELA",
                     "OPIS-WB" if name == "poz." else "OPIS-W", color=col)
            xx += w
        y -= n * TLH
        line(msp, (x, y), (x + sum(w for _, w in tc), y), "S-TABELA", color=8)
    return True


def side_panel(msp, bd, stats, y_view_bottom):
    x = 306.0 + 4
    y = 262.0
    text(msp, "Kolory ramek rzędów (jak szyny E10/E11)", (x, y), 1.8, "S-OPISY", "OPIS-B")
    y -= 4.0
    for k in ("B1", "B2", "N", "SELV"):
        rect(msp, x, y - 0.6, x + 8, y + 1.6, "S-RAMKI", color=L.BUS_COL[k], lineweight=35, linetype="CONTINUOUS")
        text(msp, L.BUS_NAME[k], (x + 10, y), 1.5, "S-OPISY", "OPIS-W")
        y -= 3.4
    rect(msp, x, y - 0.6, x + 8, y + 1.6, "S-RAMKI", color=8)
    text(msp, "rezerwa na końcu rzędu (≥ 20 %)", (x + 10, y), 1.5, "S-OPISY", "OPIS-W")
    y -= 3.4
    rect(msp, x, y - 0.1, x + 8, y + 0.9, "S-APARATY", color=8)
    text(msp, "szyna DIN (pod aparatami)", (x + 10, y), 1.5, "S-OPISY", "OPIS-W")
    y -= 3.4
    text(msp, "1.4", (x + 4, y + 0.4), 1.5, "S-OPISY", "OPIS-WB", "MIDDLE_CENTER")
    text(msp, "pozycja: rząd 1, miejsce 4", (x + 10, y), 1.5, "S-OPISY", "OPIS-W")
    y -= 3.4
    text(msp, "kolor czerwony — zmiana rev2", (x, y), 1.5, "S-OPISY", "OPIS-W", color=RED)
    y -= 5.0
    n = len(bd["rows"])
    per = math.ceil(n / bd["fields"])
    need = per * 125 + 250 + bd["lz"]
    H = int(re.search(r"×\s*(\d+)\s*×", bd["dims"]).group(1))
    fits = need <= H
    notes = [
        "Rząd 1: wejście (rozłącznik, SPD, pomiar); dalej grupy szyny B1, B2 (za K-B2), N; moduły wykonawcze; na dole automatyka SELV 24 V za przegrodą (kolejność jak E10/E11).",
        "Grupa RCD nie jest dzielona między rzędy; obwody z własnym RCD lub RCBO tej samej szyny zestawiono w jednym rzędzie.",
        "Szerokości modułowe orientacyjne — zweryfikować po doborze katalogowym aparatów.",
        f"Rzędy: {n} × 24 mod. (rev1: {bd['rows1']}); obudowa {bd['dims']} mm"
        + (f" — {bd['fields']} pola po {per} rzędów" if bd["fields"] > 1 else "")
        + f"; wysokość pola ≈ {per} × 125 + 250" + (f" + LZ / półka {bd['lz']}" if bd["lz"] else "") + f" = {need} mm ≤ {H} mm — mieści układ"
        + ("" if bd["dims"] == bd["dims1"] else f" (rev1: {bd['dims1']})") + "; zamówienie po decyzji o lokalizacji (E15). [rev2]"
        + " Lokalizacja i obudowa do decyzji (E15) — nie zamawiać przed zatwierdzeniem. [rev2]",
        bd["note"],
    ]
    for s in notes:
        col = RED if "[rev2]" in s else None
        for i, ln in enumerate(L.wrap(s, 1.5, 98, "OPIS-W")):
            text(msp, ("• " if i == 0 else "   ") + ln, (x, y), 1.5, "S-OPISY", "OPIS-W", color=col)
            y -= 2.2
        y -= 0.6
    return y, fits, need


def build():
    out = []
    summary = {}
    for bid, bd in boards().items():
        doc = L.new_doc()
        msp = doc.modelspace()
        sh = Sheet(msp, "A3", 1.0, (0, 0), bd["code"], bd["title"],
                   "Widok elewacji bez skali • 1 rząd = 1 grupa (kolejność E10/E11) • rzędy 24 mod. • pozycje „rząd.miejsce” • [rev2] przerysowano")
        yb, table, stats = draw_view(msp, bd)
        yn, fits, need = side_panel(msp, bd, stats, yb)
        ok = draw_table(msp, table, yb - 4.0, min(yb - 4.0, yn - 3.0), bd["code"])
        fn = L.OUT / f"{bd['code']}.dxf"
        doc.saveas(str(fn))
        out.append((fn, sh.window))
        summary[bid] = {"rows": len(bd["rows"]), "rows_rev1": bd["rows1"], "dims_rev1": bd["dims1"], "dims": bd["dims"],
                        "fields": bd["fields"], "need_mm": need, "fits": fits,
                        "devices": len(table)}
        print(bd["code"], bid, f"rzędów {len(bd['rows'])}, aparatów {len(table)}, potrzeba {need} mm, mieści: {fits}, tabela OK: {ok}")
    (L.OUT / "e14_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    return out


if __name__ == "__main__":
    res = {}
    for fn, win in build():
        res[fn.stem] = {"dxf": str(fn), "window": win, "paper": "A3", "scale": 1}
    wf = L.OUT / "windows.json"
    old = json.loads(wf.read_text()) if wf.exists() else {}
    for k in ("E14.1", "E14.2", "E14.3"):
        old.pop(k, None)
    old.update(res)
    wf.write_text(json.dumps(old, indent=1))
