# -*- coding: utf-8 -*-
"""E12 — automatyka: połączenia typowe (E12.1–E12.2) i schematy zacisków modułów (E12.3…)."""
import json
import re
from collections import defaultdict

import bglib as L
from bglib import Sheet, text, line, pline, rect, arrow, SPEC
import symbols

POINTS = SPEC["points"]
BOARD_ALIAS = {"RPral": "RPral", "R-AUT": "R-AUT", "RG": "RG", "RP1": "RP1"}


RED = L.REV_COLOR


def T(msp, s, x, y, h=1.8, st="OPIS-W", al="LEFT", lay="S-OPISY", rot=0, color=None):
    return text(msp, s, (x, y), h, lay, st, al, rot=rot, color=color)


def notes_block(msp, x, y, items, width=120, h=1.5, step=2.3):
    """Uwagi zawijane (bez ucinania); zwraca y po ostatnim wierszu."""
    for s in items:
        col = RED if "[rev2]" in s else None
        for i, ln in enumerate(L.wrap(s, h, width, "OPIS-W")):
            T(msp, ("" if i == 0 else "   ") + ln, x, y, h, color=col)
            y -= step
        y -= 0.4
    return y


def box(msp, x1, y1, x2, y2, title=None, lines=(), lay="S-APARATY", th=1.9):
    rect(msp, x1, y1, x2, y2, lay)
    if title:
        T(msp, title, x1 + 1.2, y2 - th - 0.8, th, "OPIS-WB")
    for k, s in enumerate(lines):
        T(msp, s, x1 + 1.2, y2 - th - 3.6 - k * 2.3, 1.55)


def term(msp, x, y, lab=None, side="L"):
    msp.add_blockref("S_ZACISK", (x, y), dxfattribs={"layer": "S-APARATY"})
    if lab:
        T(msp, lab, x + (-1.2 if side == "L" else 1.2), y + 0.9, 1.4, "OPIS-W", "RIGHT" if side == "L" else "LEFT")


def ins(msp, name, x, y, s=1.0, rot=0.0, sx=None):
    return msp.add_blockref(name, (x, y), dxfattribs={"layer": "S-APARATY", "xscale": sx or s, "yscale": s,
                                                       "rotation": rot})


def W(msp, pts, lay="S-PRZEWODY", **kw):
    return pline(msp, pts, lay, **kw)


def frame(msp, x1, y1, x2, y2, title, nr):
    rect(msp, x1, y1, x2, y2, "S-RAMKI")
    T(msp, f"{nr}. {title}", x1 + 2, y2 - 4.2, 2.2, "OPIS-WB")


# ----------------------------------------------------------------------------- typowe
def typ_kl(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Stacja przycisków KL → wejścia modułów (24 V SELV, Cat.6)", 1)
    box(msp, x + 6, y + 30, x + 34, y + 78, "KLn", ["stacja 4-klaw.", "zestyki NO", "bezpotencjałowe"])
    for k in range(4):
        yy = y + 40 + k * 8
        ins(msp, "S_NO", x + 26, yy - 3.5, 0.55, 90)
        T(msp, f"k{k+1}", x + 22, yy + 0.8, 1.5, "OPIS-WB", "RIGHT")
    W(msp, [(x + 30, y + 70), (x + 30, y + 34)])
    T(msp, "+24 V (para 1)", x + 36, y + 73.5, 1.5)
    box(msp, x + 72, y + 20, x + 118, y + 84, "Moduł M-IO / M-PWM", ["(ta sama rozdzielnica", "co sterowane wyjście)"])
    labs = ["IOx.DIyy", "IOx.DIyy", "PWMx.INz", "IOx.DIyy"]
    for k in range(4):
        yy = y + 40 + k * 8
        W(msp, [(x + 30, yy), (x + 72, yy)])
        term(msp, x + 72, yy, None)
        T(msp, labs[k], x + 74, yy - 0.7, 1.5)
        T(msp, f"para {2 + k // 2}", x + 46, yy + 0.7, 1.4)
    W(msp, [(x + 50, y + 70), (x + 72, y + 70)], "S-STER")
    T(msp, "+24 V z PS24 (bezp. elektron.)", x + 74, y + 69.4, 1.4)
    W(msp, [(x + 30, y + 30), (x + 30, y + 26), (x + 72, y + 26)], "S-STER")
    T(msp, "GND (para 1)", x + 74, y + 25.4, 1.4)
    for k, s in enumerate(["Kabel U/UTP Cat.6: para 1 = +24 V / GND, pary 2–4 = klawisze (po 1 żyle na klawisz, wspólny +24 V).",
                           "Każdy klawisz → własne wejście w module tej samej rozdzielnicy co sterowane wyjście (D1).",
                           "Klawisz LED/CCT → wejście IN modułu PWM; klawisz 230 V / napędu → DI modułu IO.",
                           "Puszka KL głęboka Ø60 + zapasowy peszel Ø20 do sufitu; h = 105 cm (70 cm przy łóżku)."]):
        T(msp, s, x + 3, y + 14 - k * 2.6, 1.5)


def typ_sensor(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Czujnik obecności MW/CZ (24 V, NO) → DI M-IO i IN M-PWM", 2)
    box(msp, x + 6, y + 36, x + 36, y + 76, "MW / CZ / PNO", ["24 V DC", "wyjście NO", "próg lx, czas"])
    ins(msp, "S_NO", x + 30, y + 46, 0.6, 90)
    T(msp, "OUT NO", x + 22, y + 53, 1.4, "OPIS-W", "RIGHT")
    box(msp, x + 80, y + 54, x + 118, y + 76, "M-IO", ["IOx.DIyy"])
    box(msp, x + 80, y + 26, x + 118, y + 48, "M-PWM", ["PWMx.INz"])
    W(msp, [(x + 36, y + 50), (x + 60, y + 50), (x + 60, y + 64), (x + 80, y + 64)])
    W(msp, [(x + 60, y + 50), (x + 60, y + 38), (x + 80, y + 38)])
    msp.add_blockref("S_KROPKA", (x + 60, y + 50), dxfattribs={"layer": "S-PRZEWODY"})
    W(msp, [(x + 36, y + 70), (x + 50, y + 70)], "S-STER")
    T(msp, "+24 V / GND z PS24 (para 1)", x + 37, y + 72, 1.4)
    for k, s in enumerate(["Styk czujnika równolegle do DI modułu IO (oprawy 230 V) i IN modułu PWM (LED) — tryb dzień/noc z RTC modułu.",
                           "Czujniki sufitowe w puszce Ø60; PNO przypodłogowe h 20 cm, wąskie pole.",
                           "Kabel U/UTP Cat.6 do rozdzielnicy (home-run)."]):
        T(msp, s, x + 3, y + 14 - k * 2.6, 1.5)


def typ_drive(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Napęd osłony 230 V — wyjścia ZAŁ + KIER (blokada sprzętowa ↑↓)", 3)
    W(msp, [(x + 10, y + 82), (x + 10, y + 74)])
    T(msp, "L z obwodu napędów (np. RPral-Q09 B10, grupa P3)", x + 12, y + 80, 1.5)
    ins(msp, "S_NO", x + 10, y + 62, 1.0)
    T(msp, "DO ZAŁ", x + 13, y + 69, 1.6, "OPIS-WB")
    T(msp, "IOx.DO(n)", x + 13, y + 66.6, 1.4)
    W(msp, [(x + 10, y + 62), (x + 10, y + 56), (x + 30, y + 56), (x + 30, y + 52)])
    # przełączny KIER
    ins(msp, "S_PRZEL", x + 30, y + 40, 1.0, 180)
    T(msp, "DO KIER (przełączny)", x + 36, y + 49, 1.6, "OPIS-WB")
    T(msp, "IOx.DO(n+1): spocz. = ↓, zał. = ↑", x + 36, y + 46.6, 1.4)
    W(msp, [(x + 26, y + 28), (x + 26, y + 20), (x + 70, y + 20), (x + 70, y + 52)])
    W(msp, [(x + 34, y + 28), (x + 34, y + 24), (x + 78, y + 24), (x + 78, y + 52)])
    T(msp, "↑", x + 70, y + 54, 2.0, "OPIS-B", "MIDDLE_CENTER")
    T(msp, "↓", x + 78, y + 54, 2.0, "OPIS-B", "MIDDLE_CENTER")
    ins(msp, "S_M", x + 74, y + 68, 1.0, 180)
    T(msp, "M", x + 74, y + 72.2, 2.2, "OPIS-B", "MIDDLE_CENTER")
    T(msp, "Nn  napęd 230 V", x + 82, y + 74, 1.7, "OPIS-WB")
    T(msp, "N, PE z obwodu", x + 82, y + 71.6, 1.4)
    T(msp, "YDYp 4×1,5 (L↑, L↓, N, PE)", x + 82, y + 38, 1.5)
    for k, s in enumerate(["Jednoczesne ↑↓ niemożliwe sprzętowo: KIER przełącza fazę między ↑ i ↓, ZAŁ podaje napięcie.",
                           "Czas ruchu 60 s; WIATR (WS02) → DI: podniesienie i blokada klawiszy (+10 min po zwolnieniu).",
                           "Wyjścia DO 16 A AC-1; kolejność: najpierw KIER, po 0,3 s ZAŁ (logika ESPHome)."]):
        T(msp, s, x + 3, y + 14 - k * 2.6, 1.5)


def typ_light(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Oświetlenie 230 V z wyjścia M-IO oraz oprawa ściemniana (M-DIM)", 4)
    # przekaźnik
    W(msp, [(x + 12, y + 84), (x + 12, y + 76)])
    T(msp, "L obwodu oświetl. (B10, RCD grupy)", x + 14, y + 82, 1.5)
    ins(msp, "S_NO", x + 12, y + 64, 1.0)
    T(msp, "IOx.DOyy", x + 15, y + 71, 1.6, "OPIS-WB")
    W(msp, [(x + 12, y + 64), (x + 12, y + 52)])
    ins(msp, "S_LAMP", x + 12, y + 52)
    T(msp, "oprawa / grupa (mostki)", x + 16, y + 49, 1.4)
    T(msp, "YDYp 3×1,5", x + 14, y + 58, 1.4)
    # dimmer
    box(msp, x + 52, y + 40, x + 92, y + 78, "M-DIM", ["Shelly Pro Dimmer 2PM", "L, N, O1, O2", "SW1, SW2 (230 V)"])
    W(msp, [(x + 44, y + 84), (x + 44, y + 70), (x + 52, y + 70)])
    T(msp, "L", x + 46, y + 71, 1.4)
    ins(msp, "S_NO", x + 100, y + 66, 0.9)
    T(msp, "IOx.DOyy „lustro”", x + 103, y + 72, 1.5, "OPIS-WB")
    W(msp, [(x + 100, y + 76.8), (x + 100, y + 82), (x + 44, y + 82)])
    W(msp, [(x + 100, y + 66), (x + 100, y + 60), (x + 92, y + 60)])
    T(msp, "SW1", x + 93, y + 61, 1.4)
    W(msp, [(x + 72, y + 40), (x + 72, y + 30)])
    ins(msp, "S_LAMP", x + 72, y + 30)
    T(msp, "O1 → oprawa TE", x + 76, y + 31, 1.5)
    for k, s in enumerate(["Przycisk → DI modułu IO → logika → wyjście „lustro” DO → wejście SW1 ściemniacza (ta sama rozdzielnica).",
                           "Długie przytrzymanie = ściemnianie (tryb przycisku w M-DIM); działa bez HA i bez LAN.",
                           "Oprawy ściemniane: zgodne z TE (trailing edge); minimalne obciążenie wg DTR ściemniacza."]):
        T(msp, s, x + 3, y + 14 - k * 2.6, 1.5)


def typ_led(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Taśmy LED 24 V — grupy A, B, C (reguła D2)", 5)
    # A
    T(msp, "A", x + 6, y + 82, 2.4, "OPIS-B")
    ins(msp, "S_PSU", x + 22, y + 80, 0.8)
    T(msp, "zasilacz w LZ", x + 15, y + 74, 1.3)
    box(msp, x + 36, y + 74, x + 58, y + 86, "M-PWM", ["CHn"], th=1.6)
    W(msp, [(x + 28.4, y + 80), (x + 36, y + 80)])
    W(msp, [(x + 58, y + 80), (x + 80, y + 80)])
    T(msp, "YDYp 3×2,5 „24 V DC” ≤ 12 m, Δu ≤ 3 %", x + 60, y + 82.4, 1.35)
    rect(msp, x + 80, y + 78.5, x + 118, y + 81.5, "S-APARATY")
    T(msp, "taśma CCT/mono", x + 82, y + 76, 1.35)
    # B
    T(msp, "B", x + 6, y + 60, 2.4, "OPIS-B")
    ins(msp, "S_NO", x + 14, y + 52, 0.7)
    T(msp, "IOx.DOyy 230 V", x + 17, y + 59, 1.4)
    W(msp, [(x + 14, y + 60.4), (x + 14, y + 64)])
    W(msp, [(x + 14, y + 52), (x + 14, y + 48), (x + 40, y + 48), (x + 40, y + 54)])
    T(msp, "YDYp 3×1,5", x + 20, y + 49.2, 1.35)
    ins(msp, "S_PSU", x + 46, y + 58, 0.8)
    T(msp, "zasilacz lokalny (mebel, rewizja)", x + 42, y + 50.2, 1.3)
    ins(msp, "S_NO", x + 62, y + 54.5, 0.6, 90)
    T(msp, "kontaktron (24 V)", x + 56, y + 62, 1.3)
    W(msp, [(x + 52.4, y + 58), (x + 58, y + 58)])
    W(msp, [(x + 65, y + 58), (x + 80, y + 58)])
    rect(msp, x + 80, y + 56.5, x + 118, y + 59.5, "S-APARATY")
    # C
    T(msp, "C", x + 6, y + 38, 2.4, "OPIS-B")
    box(msp, x + 12, y + 30, x + 32, y + 42, "M-PWM", ["CHn"], th=1.6)
    W(msp, [(x + 32, y + 36), (x + 56, y + 36)], "S-STER")
    T(msp, "Cat.6 (sygnał PWM)", x + 34, y + 37.2, 1.35)
    box(msp, x + 56, y + 30, x + 78, y + 42, "repeater", ["LZ-S / LZ-J"], th=1.6)
    ins(msp, "S_PSU", x + 67, y + 22, 0.7)
    T(msp, "150 W, 230 V z IO1.DO10/DO11", x + 73, y + 20.4, 1.3)
    W(msp, [(x + 67, y + 24.8), (x + 67, y + 30)])
    W(msp, [(x + 78, y + 36), (x + 80, y + 36)])
    rect(msp, x + 80, y + 34.5, x + 118, y + 37.5, "S-APARATY")
    T(msp, "S3, S4 (LZ-S), J2 (LZ-J)", x + 82, y + 32, 1.35)
    for k, s in enumerate(["A: ściemniane ≤ 12 m od rozdzielnicy (zasilacz w przedziale LZ1/LZ2/LZ3).",
                           "B: zał./wył. lub stały poziom — 230 V z przekaźnika lub stałe; C: długie odcinki — repeater przy taśmie."]):
        T(msp, s, x + 3, y + 12 - k * 2.6, 1.5)


def typ_zrzut(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Linia ZRZUT 24 V — styczniki K-B2 (zasada fail-safe)", 7)
    box(msp, x + 6, y + 56, x + 40, y + 84, "RG-A", ["PS24-RG + DC-UPS", "RG/IO2.DO01", "(stan normalny: ZAŁ)"])
    ins(msp, "S_NO", x + 46, y + 62, 0.9)
    W(msp, [(x + 40, y + 76), (x + 46, y + 76), (x + 46, y + 72.8)])
    W(msp, [(x + 46, y + 62), (x + 46, y + 56), (x + 70, y + 56)])
    T(msp, "C447 YTKSY 2×2×0,8 → RPral", x + 48, y + 57.4, 1.4)
    T(msp, "C190 YTKSY 2×2×0,8 → RP1", x + 48, y + 52.4, 1.4)
    ins(msp, "S_COIL", x + 80, y + 50, 1.0)
    T(msp, "K-B2 (A1/A2) 24 V DC", x + 84, y + 54, 1.5, "OPIS-WB")
    W(msp, [(x + 70, y + 56), (x + 80, y + 56), (x + 80, y + 53.2)])
    W(msp, [(x + 80, y + 46.8), (x + 80, y + 42), (x + 20, y + 42), (x + 20, y + 56)], "S-STER")
    T(msp, "0 V", x + 22, y + 43.2, 1.4)
    W(msp, [(x + 75, y + 56), (x + 75, y + 64), (x + 96, y + 64)], "S-STER")
    msp.add_blockref("S_KROPKA", (x + 75, y + 56), dxfattribs={"layer": "S-PRZEWODY"})
    T(msp, "→ IO3.DI11 (RPral) / IO2.DI13 (RP1) — kontrola linii", x + 77, y + 65.2, 1.35)
    notes_block(msp, x + 3, y + 32, ["Normalnie DO01 zamknięte → cewki K-B2 zasilone → szyna B2 pod napięciem; DO01 otwiera także PMS 22 kW (st. 7) [rev2].",
                                     "ZRZUT: EPS-STATUS = wyspa i (SOC < 50 % lub P < 15 kW) → DO01 otwarte → K-B2 otwarte.",
                                     "Przerwa w kablu / brak 24 V = stan bezpieczny (B2 wyłączona). Powrót sieci: po 60 s, kolejno co 5 s.",
                                     "Test: odłączenie przewodu ZRZUT → K-B2 otwiera się (rozdz. 5.2 opisu)."], width=118, h=1.5, step=2.3)


def typ_okap(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Blokada okapu przy pracy kominka — TK01 + K-OK", 8)
    W(msp, [(x + 12, y + 84), (x + 12, y + 76)])
    T(msp, "+24 V (PS24-RA)", x + 14, y + 82, 1.5)
    ins(msp, "S_NC", x + 12, y + 64, 1.0)
    T(msp, "TK01 bimetal NC 60 °C", x + 15, y + 71, 1.5, "OPIS-WB")
    T(msp, "przy czopuchu, SiHF 2×1,0", x + 15, y + 68.6, 1.35)
    W(msp, [(x + 12, y + 64), (x + 12, y + 52)])
    ins(msp, "S_COIL", x + 12, y + 46, 1.0)
    T(msp, "K-OK 20 A, cewka 24 V DC", x + 16, y + 48, 1.5, "OPIS-WB")
    W(msp, [(x + 12, y + 42.8), (x + 12, y + 36)])
    T(msp, "0 V", x + 14, y + 37, 1.4)
    W(msp, [(x + 12, y + 58), (x + 34, y + 58)], "S-STER")
    T(msp, "→ R-AUT/IO1.DI11 (stan TK01)", x + 35, y + 57.4, 1.4)
    W(msp, [(x + 70, y + 84), (x + 70, y + 76)])
    T(msp, "L z RA-Q25 (B10, RA-N2)", x + 72, y + 82, 1.5)
    ins(msp, "S_K", x + 70, y + 64, 1.0)
    T(msp, "K-OK styk główny", x + 73, y + 71, 1.5)
    W(msp, [(x + 70, y + 64), (x + 70, y + 52)])
    ins(msp, "S_GN", x + 70, y + 52)
    T(msp, "GN22 okap (h 200, za blendą)", x + 74, y + 49, 1.4)
    T(msp, "styk pomocniczy K-OK → IO1.DI12", x + 72, y + 40, 1.4)
    for k, s in enumerate(["Kominek gorący (> 60 °C) → TK01 rozwiera → K-OK bez napięcia → okap bez zasilania (podciśnienie wykluczone).",
                           "Funkcja sprzętowa L0 — nie zależy od HA ani LAN."]):
        T(msp, s, x + 3, y + 14 - k * 2.6, 1.5)


def typ_w7(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Odcięcie wody W7 — SATEL (bez HA i LAN)", 9)
    box(msp, x + 6, y + 40, x + 44, y + 84, "SATEL INTEGRA 64 Plus", ["Z34–Z41 ← ZA01–ZA08", "OUT1/OUT2 (12 V,", "akumulator 17 Ah)", "Z49 ← krańcówka"])
    box(msp, x + 76, y + 50, x + 118, y + 80, "W7 zawór 12 V DC", ["napęd: otwórz / zamknij", "krańcówki: otw. / zamk.", "czas zamknięcia ≤ 15 s"])
    W(msp, [(x + 44, y + 70), (x + 76, y + 70)])
    W(msp, [(x + 44, y + 64), (x + 76, y + 64)])
    T(msp, "OUT1 zamknij", x + 46, y + 71.2, 1.4)
    T(msp, "OUT2 otwórz", x + 46, y + 65.2, 1.4)
    T(msp, "C120 YTKSY 3×2×0,8", x + 50, y + 60.6, 1.4)
    W(msp, [(x + 97, y + 50), (x + 97, y + 36), (x + 118, y + 36)], "S-STER")
    T(msp, "→ R-AUT/IO2.DI07 / DI08", x + 98, y + 37.2, 1.35)
    for k, s in enumerate(["Zalanie dowolnego ZA01–ZA08 → SATEL (strefa 24 h) → OUT1 → zamknięcie W7; działa z akumulatora SATEL.",
                           "Stan zaworu informacyjnie do HA przez R-AUT; reset ręczny / z manipulatora."]):
        T(msp, s, x + 3, y + 14 - k * 2.6, 1.5)


def typ_ps24(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Zasilanie 24 V DC rozdzielnicy — PS24 + DC-UPS", 6)
    W(msp, [(x + 12, y + 84), (x + 12, y + 74)])
    T(msp, "z RCBO B6 (np. RPral-Q16)", x + 14, y + 82, 1.5)
    ins(msp, "S_PSU", x + 12, y + 68, 1.0)
    T(msp, "PS24 230 V/24 V DC 10 A", x + 18, y + 70, 1.5, "OPIS-WB")
    T(msp, "(np. NDR-240-24)", x + 18, y + 67.6, 1.35)
    W(msp, [(x + 12, y + 64), (x + 12, y + 58)])
    box(msp, x + 4, y + 46, x + 28, y + 58, "DC-UPS", ["2×12 V 7 Ah"], th=1.6)
    W(msp, [(x + 28, y + 52), (x + 50, y + 52)])
    line(msp, (x + 50, y + 30), (x + 50, y + 74), "S-SZYNY", lineweight=50)
    T(msp, "+24 V", x + 51, y + 75, 1.5, "OPIS-B")
    for k, s in enumerate(["F1 moduły IO / PWM / GW", "F2 SW-DIN", "F3 pole: KL, czujniki (Cat.6)", "F4 cewki K-B2 / K-OK / przek.",
                           "F5 rezerwa"]):
        yy = y + 70 - k * 8
        W(msp, [(x + 50, yy), (x + 60, yy)])
        rect(msp, x + 60, yy - 1.4, x + 66, yy + 1.4, "S-APARATY")
        W(msp, [(x + 66, yy), (x + 74, yy)])
        T(msp, s, x + 75, yy - 0.6, 1.4)
    W(msp, [(x + 16, y + 46), (x + 16, y + 26), (x + 30, y + 26)], "S-STER")
    T(msp, "UPS-OK → DI: IO3.DI10 (RPral), IO2.DI06 (R-AUT),", x + 31, y + 25.4, 1.35)
    T(msp, "IO2.DI12 (RP1), IO2.DI06 (RG-A)", x + 31, y + 23.0, 1.35)
    for k, s in enumerate(["Bezpieczniki elektroniczne na każdy tor 24 V; SELV oddzielony od 230 V (osobne listwy i korytka w obudowie).",
                           "Autonomia 24 V przy zaniku: logika L1 działa, przekaźniki 230 V bez napięcia obwodów — zgodnie z tab. 1.3."]):
        T(msp, s, x + 3, y + 14 - k * 2.6, 1.5)


def typ_zrzut_n(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Zrzuty N z LM01 — styczniki K-ZN1…K-ZN3 (22 kW / 32 A) [rev2]", 10)
    box(msp, x + 6, y + 66, x + 30, y + 82, "LM01", ["licznik 3F RG-E", "Modbus RTU"])
    box(msp, x + 38, y + 58, x + 68, y + 84, "RG/IO2", ["ESPHome + GW-RG", "logika zrzutu L1", "(działa bez HA)"])
    W(msp, [(x + 30, y + 74), (x + 38, y + 74)], "S-STER", linetype="DASHED2")
    T(msp, "RS-485", x + 30.6, y + 75.2, 1.3)
    W(msp, [(x + 74, y + 84), (x + 122, y + 84)], "S-STER")
    T(msp, "+24 V (PS24-RG)", x + 74, y + 85.2, 1.35)
    W(msp, [(x + 74, y + 50), (x + 122, y + 50)], "S-STER")
    T(msp, "0 V", x + 74, y + 51.0, 1.35)
    W(msp, [(x + 68, y + 70), (x + 76, y + 70)], "S-STER", linetype="DASHED2")
    rows = [("DO07", "K-ZN1", "RG-Q02", "sauna W15", "3."), ("DO08", "K-ZN2", "RG-Q05", "grzałka W6", "2."),
            ("DO09", "K-ZN3", "RG-Q06", "jacuzzi JAC", "1.")]
    for k, (do, kz, q, odb, pr) in enumerate(rows):
        cx = x + 82 + k * 14
        W(msp, [(cx, y + 84), (cx, y + 75.6)], "S-STER")
        msp.add_blockref("S_KROPKA", (cx, y + 84), dxfattribs={"layer": "S-PRZEWODY"})
        ins(msp, "S_NO", cx, y + 66, 0.8)
        T(msp, do, cx + 1.2, y + 72.4, 1.35, "OPIS-WB", color=RED)
        W(msp, [(cx, y + 66), (cx, y + 60.4)], "S-STER")
        ins(msp, "S_COIL", cx, y + 57.4, 0.8)
        T(msp, kz, cx + 2.8, y + 55.0, 1.3, "OPIS-WB", color=RED)
        W(msp, [(cx, y + 54.8), (cx, y + 50)], "S-STER")
        msp.add_blockref("S_KROPKA", (cx, y + 50), dxfattribs={"layer": "S-PRZEWODY"})
        T(msp, q, cx, y + 46.0, 1.35, "OPIS-WB", "MIDDLE_CENTER")
        T(msp, odb, cx, y + 43.6, 1.3, al="MIDDLE_CENTER")
        T(msp, f"zrzut {pr}", cx, y + 41.2, 1.3, al="MIDDLE_CENTER")
    notes_block(msp, x + 3, y + 36, [
        "PMS: LM01 mierzy prądy faz; logika w RG/IO2 (ESPHome) + GW-RG, bez HA: prąd fazy > 30 A przez 5 s albo > 32 A przez 2 s (dalej co 1 s) → kolejny stopień (nieaktywne pomijane): 1 ładowanie BESS, 2 EV (DLB → 0), 3 OG/ŚW/RS-D2/DZ-P/NAW (DO), 4 JAC (K-ZN3), 5 W6 (K-ZN2), 6 sauna W15 (K-ZN1), 7 szyna B2 (K-B2), 8 EVU PC; 9 bufor BESS. [rev2]",
        "Powrót po 60 s, gdy rezerwa do 32 A przekracza moc odbioru; kolejno co 5 s, w odwrotnej kolejności. [rev2]",
        "Fail-safe: cewka zasilona = odbiór dozwolony; brak 24 V lub awaria modułu = odbiór odłączony. Styczniki 4P 25 A AC-1 w RG-E za MCB RG-Q02 / Q05 / Q06 (E10.3). [rev2]",
    ], width=118, h=1.45, step=2.2)


def typ_nocne(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Światła nocne KN / LN — oprawa 230 V Ø60 z wyjścia DO [rev2]", 11)
    W(msp, [(x + 12, y + 86), (x + 12, y + 76)])
    T(msp, "L obwodu oświetlenia (np. RPral-Q01 B10, grupa P1)", x + 14, y + 84.4, 1.45)
    ins(msp, "S_NO", x + 12, y + 64, 1.0)
    T(msp, "IOx.DOyy — adres jak w rev1", x + 15, y + 71, 1.5, "OPIS-WB")
    T(msp, "np. LN01 → RPral/IO1.DO07, KN-P1 → RPral/IO1.DO03", x + 15, y + 68.6, 1.35)
    W(msp, [(x + 12, y + 64), (x + 12, y + 52)])
    T(msp, "YDYp 3×1,5", x + 14, y + 57.6, 1.4)
    ins(msp, "S_LAMP", x + 12, y + 52)
    T(msp, "Oprawa ścienna dopuszkowa Ø60, 230 V, 1–3 W, 2700 K", x + 17, y + 49.4, 1.5, "OPIS-WB", color=RED)
    T(msp, "KN: h 30 cm (komunikacja) • LN: h 25–30 cm przy łóżku", x + 17, y + 46.8, 1.4, color=RED)
    ins(msp, "S_PSU", x + 98, y + 72, 0.8)
    line(msp, (x + 92, y + 66), (x + 104, y + 78), "E-ZMIANY")
    line(msp, (x + 92, y + 78), (x + 104, y + 66), "E-ZMIANY")
    T(msp, "zasilacz 24 V 20 W w szafce", x + 86, y + 62.0, 1.35, color=RED)
    T(msp, "nocnej (rev1) — usunięty", x + 86, y + 59.6, 1.35, color=RED)
    notes_block(msp, x + 3, y + 38, [
        "Dotyczy LN01–LN05 oraz KN-P1, KN-P2, KN1a/b, KN2a/b: oprawy 230 V z wyjścia DO modułu IO (adresy jak w rev1); LN zmienione z grupy LED B na oprawę 230 V. [rev2]",
        "Sterowanie: czujnik ruchu przypodłogowy PNO i tryb nocny (RTC modułu) oraz klawisze KL — logika L1 w module, bez HA.",
        "Puszka Ø60 głęboka; LN — położenie przy łóżku wg projektu wnętrz (U11), do potwierdzenia przez inwestora. [rev2]",
    ], width=118, h=1.45, step=2.2)


def typ_lustro(msp, x, y):
    frame(msp, x, y, x + 126, y + 96, "Lustro i mata antyparowa — osobne wyjścia DO, YDYp 4×1,5 [rev2]", 12)
    W(msp, [(x + 14, y + 86), (x + 14, y + 78)])
    W(msp, [(x + 14, y + 84), (x + 34, y + 84), (x + 34, y + 78)])
    msp.add_blockref("S_KROPKA", (x + 14, y + 84), dxfattribs={"layer": "S-PRZEWODY"})
    T(msp, "L obwodu łazienki (RPral-Q03 / RP1-Q01)", x + 37, y + 85.6, 1.4)
    ins(msp, "S_NO", x + 14, y + 66, 1.0)
    ins(msp, "S_NO", x + 34, y + 66, 1.0)
    T(msp, "LED", x + 16.4, y + 73.2, 1.5, "OPIS-WB", color=RED)
    T(msp, "DO02 / DO07", x + 16.4, y + 70.8, 1.3, color=RED)
    T(msp, "mata", x + 36.4, y + 73.2, 1.5, "OPIS-WB", color=RED)
    T(msp, "DO10 / DO10", x + 36.4, y + 70.8, 1.3, color=RED)
    W(msp, [(x + 14, y + 66), (x + 14, y + 52)])
    W(msp, [(x + 34, y + 66), (x + 34, y + 52)])
    T(msp, "YDYp 4×1,5", x + 36.4, y + 60.0, 1.4, "OPIS-WB", color=RED)
    T(msp, "L-LED, L-mata, N, PE", x + 36.4, y + 57.6, 1.35, color=RED)
    rect(msp, x + 8, y + 40, x + 44, y + 52, "S-APARATY")
    T(msp, "puszka za lustrem", x + 10, y + 47.6, 1.45, "OPIS-WB")
    T(msp, "h 200 cm (U11)", x + 10, y + 45.2, 1.35)
    W(msp, [(x + 44, y + 49), (x + 72, y + 49), (x + 72, y + 47)])
    ins(msp, "S_LAMP", x + 72, y + 47)
    T(msp, "LED lustra 230 V (zasilacz w lustrze)", x + 76, y + 44.2, 1.35)
    W(msp, [(x + 44, y + 43), (x + 100, y + 43), (x + 100, y + 41)])
    ins(msp, "S_R", x + 100, y + 41)
    T(msp, "mata W1 / W13", x + 104, y + 37.6, 1.35)
    notes_block(msp, x + 3, y + 31, [
        "Łazienka 1.05: Ł2 → RPral/IO2.DO02, W1 → RPral/IO2.DO10, kabel C343. Łazienka 2.03: ŁP2.03.04 → RP1/IO1.DO07, W13 → RP1/IO1.DO10, kabel C361. [rev2]",
        "Klawisz KL5.k2 (IO2.DI02) i KL18.k2 (IO1.DI06): krótko → LED lustra, długo → mata (30 min). Dopuszczalne dwa kable YDYp 3×1,5 zamiast 4×1,5. [rev2]",
    ], width=118, h=1.45, step=2.2)


def build_typicals():
    out = []
    pages = [("E12.1", "Automatyka — połączenia typowe (1/2)", [typ_kl, typ_sensor, typ_drive, typ_light, typ_led, typ_ps24]),
             ("E12.2", "Automatyka — połączenia typowe (2/2): bezpieczeństwo L0, zrzuty N, światła nocne, lustro",
              [typ_zrzut, typ_okap, typ_w7, typ_zrzut_n, typ_nocne, typ_lustro])]
    for code, title, fns in pages:
        doc = L.new_doc()
        symbols.define_schem_blocks(doc)
        msp = doc.modelspace()
        sh = Sheet(msp, "A3", 1.0, (0.0, 0.0), code, title,
                   "BoneIO / ESPHome (D1): przycisk i sterowane wyjście w tej samej rozdzielnicy • 24 V SELV • symbole PN-EN 60617")
        slots = [(22, 170), (150, 170), (278, 170), (22, 72), (150, 72), (278, 72)]
        if len(fns) <= 3:
            slots = [(22, 170), (150, 170), (278, 170)]
        for (sx, sy), fn in zip(slots, fns):
            fn(msp, sx, sy)
        if code == "E12.2":
            y = 66
            T(msp, "Zasady wspólne funkcji bezpieczeństwa (warstwa L0 — tab. 1.2 specyfikacji):", 22, y, 2.0, "OPIS-WB")
            for k, s in enumerate([
                "• Żadna funkcja bezpieczeństwa nie przechodzi przez HA ani przez LAN: RCD/MCB, ZRZUT B2 i zrzuty N, blokada okapu, strefy CO (czujnik sterujący → listwa → siłownik), alarm wiatrowy, zawór W7, krańcówki bram.",
                "• Moduły ESPHome realizują logikę L1 lokalnie (przycisk → wyjście, czujnik → światło, blokada kierunków, tryb nocny z RTC) — bez HA i bez LAN; wymagają 24 V z PS24 + DC-UPS.",
                "• Sceny, DLB, CWU po obecności, nawadnianie wg pogody (L2) wymagają LAN i HA; brak funkcji zależnych od chmury (L3 opcjonalna).",
                "• Testy odbiorcze HA-off, LAN-off, Switch-DIN-off, EPS, ZRZUT fail-safe, Wiatr, Zalanie — wg rozdz. 5.2 specyfikacji, protokół z ID punktów."]):
                for i, ln in enumerate(L.wrap(s, 1.6, 202, "OPIS-W")):
                    T(msp, ("" if i == 0 else "   ") + ln, 22, y - 4 - k * 5.4 - i * 2.3, 1.6)
        fn = L.OUT / f"{code}.dxf"
        doc.saveas(str(fn))
        out.append((fn, sh.window))
    return out


# ----------------------------------------------------------------------------- zaciski modułów
def addr_points(board, unit, ch):
    """Punkty i kable przypisane do adresu (np. RPral, IO1, DO05)."""
    res = []
    pat = re.compile(rf"(?:^|[^\w])(?:{re.escape(board)}/|RA/)?{unit}\.{ch}(?:\b|$)")
    for p in POINTS:
        b = p["board"]
        ctrl = p["ctrl"]
        if b != board and not ctrl.startswith(board + "/") and not (board == "R-AUT" and "RA/" in ctrl):
            continue
        if pat.search(ctrl):
            res.append(p)
    return res


def parse_alloc(board, spec=None):
    rows = (spec or SPEC)["io"].get(board, [])
    mods = {}
    for r in rows:
        unit = r["module"].split("/")[1]
        items = []
        for it in r["assign"].split(";"):
            it = it.strip()
            m = re.match(r"(DO\d\d|DI\d\d|CH\d(?:-\d)?|IN\d|O\d|RS485)\s+(.*)", it)
            if m:
                items.append((m.group(1), m.group(2)))
        mods[unit] = {"items": items, "used": r["used"], "cap": r["cap"], "free": r["free"]}
    return mods


def cable_for(board, unit, ch, label):
    pts = addr_points(board, unit, ch)
    cabs = []
    for p in pts:
        key = re.search(r"k\d", label)
        if p["cable"] and p["cable"] not in ("—", "-") and p["cable"] not in cabs:
            cabs.append(p["cable"])
    return pts, cabs


def expand_items(m):
    items = dict()
    for ch, lab in m["items"]:
        if "-" in ch and ch.startswith("CH"):
            a, b = ch[2:].split("-")
            for k in range(int(a), int(b) + 1):
                items[f"CH{k}"] = lab + f" ({ch})"
        else:
            items.setdefault(ch, lab)
    return items


def strip(msp, x, y, unit, board, mods, kind, mods1=None):
    """Rysuje moduł z zaciskami: kind = IO | PWM | DIM | GW. Zmiany względem rev1 kolorem."""
    m = mods[unit]
    items = expand_items(m)
    m1 = (mods1 or {}).get(unit)
    items1 = expand_items(m1) if m1 else {}
    chg = lambda ch: items.get(ch) != items1.get(ch)
    if kind == "IO":
        tops = [f"DO{k:02d}" for k in range(1, 17)]
        bots = [f"DI{k:02d}" for k in range(1, 25)]
        title = f"{board}/{unit} — M-IO (ESP32 Ethernet, 24 DI 24 V / 16 DO 16 A)"
    elif kind == "PWM":
        tops = [f"CH{k}" for k in range(1, 9)]
        bots = [f"IN{k}" for k in range(1, 9)]
        title = f"{board}/{unit} — M-PWM 8×CH 24 V / 8×IN"
    elif kind == "DIM":
        tops = ["O1", "O2"]
        bots = ["SW1", "SW2"]
        title = f"{board}/{unit} — M-DIM 2×200 W TE"
    else:
        tops, bots = [], []
        title = f"{board}/{unit} — GW-RS485 Modbus RTU↔TCP"
    pitch = 8.2
    n = max(len(bots), len(tops), 1)
    occ = f"zajęte: {m['used']}  •  pojemność: {m['cap']}  •  rezerwa: {m['free']}"
    occ_chg = bool(m1 and m1["used"] != m["used"])
    if occ_chg:
        occ += "  [rev2]"
    w = max(60.0, n * pitch + 6, L.text_width(title, 2.0, "OPIS-WB") + 5, L.text_width(occ, 1.6, "OPIS-W") + 5)
    rect(msp, x, y, x + w, y + 12, "S-APARATY")
    T(msp, title, x + 2, y + 7.4, 2.0, "OPIS-WB")
    T(msp, occ, x + 2, y + 3.0, 1.6, color=RED if occ_chg else None)
    for k, ch in enumerate(tops):
        cx = x + 4 + k * pitch + pitch / 2
        msp.add_blockref("S_ZACISK", (cx, y + 12), dxfattribs={"layer": "S-APARATY"})
        T(msp, ch, cx - 0.7, y + 13.3, 1.45, "OPIS-WB", "RIGHT")
        lab = items.get(ch)
        col = RED if chg(ch) else None
        if lab:
            pts, cabs = cable_for(board, unit, ch, lab)
            s = lab + (" · " + ", ".join(cabs) if cabs else "") + (" [rev2]" if col else "")
            line(msp, (cx, y + 12.6), (cx, y + 17), "S-PRZEWODY")
            parts = L.wrap(s, 1.6, 44, "OPIS-W")
            if len(parts) > 3:
                print("  !! opis zacisku ucięty:", board, unit, ch, s)
            for i, ptxt in enumerate(parts[:3]):
                T(msp, ptxt, cx + 0.7 + i * 2.0, y + 18, 1.6 if i == 0 else 1.5, rot=90, color=col)
        else:
            T(msp, "rez." + (" — zwolnione [rev2]" if col else ""), cx + 0.7, y + 18, 1.4,
              lay="S-TABELA" if not col else "S-OPISY", rot=90, color=col)
    for k, ch in enumerate(bots):
        cx = x + 4 + k * pitch + pitch / 2
        msp.add_blockref("S_ZACISK", (cx, y), dxfattribs={"layer": "S-APARATY"})
        T(msp, ch, cx - 0.7, y - 2.9, 1.45, "OPIS-WB", "RIGHT")
        lab = items.get(ch)
        col = RED if chg(ch) else None
        if lab:
            pts, cabs = cable_for(board, unit, ch, lab)
            s = lab + (" · " + ", ".join(cabs) if cabs else "") + (" [rev2]" if col else "")
            line(msp, (cx, y - 0.6), (cx, y - 5), "S-STER")
            parts = L.wrap(s, 1.6, 40, "OPIS-W")
            if len(parts) > 3:
                print("  !! opis zacisku ucięty:", board, unit, ch, s)
            for i, ptxt in enumerate(parts[:3]):
                T(msp, ptxt, cx + 0.7 + i * 2.0, y - 6, 1.6 if i == 0 else 1.5, al="RIGHT", rot=90, color=col)
        else:
            T(msp, "rez." + (" — zwolnione [rev2]" if col else ""), cx + 0.7, y - 6, 1.4, al="RIGHT",
              lay="S-TABELA" if not col else "S-OPISY", rot=90, color=col)
    if kind == "GW":
        rs = [lab for ch, lab in m["items"] if ch == "RS485"]
        for k, lab in enumerate(rs):
            T(msp, f"RS-485 urządzenie {k+1}: {lab}", x + 4, y - 4 - k * 2.6, 1.7)
    return w


def build_module_sheets():
    out = []
    plan = [
        ("E12.3", "RG", [("IO1", "IO"), ("IO2", "IO")]),
        ("E12.4", "RG", [("IO3", "IO"), ("GW", "GW")]),
        ("E12.5", "R-AUT", [("IO1", "IO"), ("IO2", "IO")]),
        ("E12.6", "R-AUT", [("PWM1", "PWM"), ("PWM2", "PWM"), ("DIM1", "DIM"), ("DIM2", "DIM"), ("GW", "GW")]),
        ("E12.7", "RPral", [("IO1", "IO"), ("IO2", "IO")]),
        ("E12.8", "RPral", [("IO3", "IO"), ("PWM1", "PWM"), ("PWM2", "PWM")]),
        ("E12.9", "RPral", [("DIM1", "DIM"), ("GW", "GW")]),
        ("E12.10", "RP1", [("IO1", "IO"), ("IO2", "IO")]),
        ("E12.11", "RP1", [("PWM1", "PWM"), ("PWM2", "PWM"), ("GW", "GW")]),
    ]
    board_name = {"RG": "RG-A (garaż 1.15)", "R-AUT": "R-AUT (1.14)", "RPral": "RPral (1.03)", "RP1": "RP1 (2.07)"}
    for code, board, units in plan:
        mods = parse_alloc(board)
        mods1 = parse_alloc(board, L.SPEC1)
        doc = L.new_doc()
        symbols.define_schem_blocks(doc)
        msp = doc.modelspace()
        sh = Sheet(msp, "A3", 1.0, (0.0, 0.0), code, f"Schemat zacisków modułów automatyki — {board_name[board]}",
                   "Przydział wejść/wyjść wg tab. 4.4 specyfikacji • opis zacisku: funkcja · kabel • „rez.” = kanał rezerwowy (≥ 30 %)")
        # rozmieszczenie: duże moduły IO po 2 na arkusz, małe obok siebie
        slots_io = [(26, 196), (26, 104)]
        si = 0
        xs, ys = 26, 196
        for unit, kind in units:
            if unit not in mods:
                continue
            if kind == "IO":
                x, y = slots_io[si]
                si += 1
                strip(msp, x, y, unit, board, mods, kind, mods1)
            else:
                if kind == "GW":
                    x, y = (26 if si == 0 else 250), (196 if si == 0 else 104)
                    if code in ("E12.6", "E12.9", "E12.11"):
                        x, y = 26, 128
                    strip(msp, x, y, unit, board, mods, kind, mods1)
                else:
                    if si >= 1 and code == "E12.8":
                        x, y = (26 if unit == "PWM1" else 120), 104
                    else:
                        x, y = xs, ys
                        xs += 98
                        if xs > 330:
                            xs, ys = 26, ys - 82
                    strip(msp, x, y, unit, board, mods, kind, mods1)
        # legenda
        lx = 250 if code in ("E12.3", "E12.5", "E12.7", "E12.10") else 250
        notes = ["Zaciski modułów opisać adresem i funkcją (np. IO1.DI05 = KL4.k1); kable opaskami Cxxx.",
                 "DI: wejścia 24 V DC (opto), wspólny GND z PS24 rozdzielnicy; przyciski KL i czujniki — styki NO.",
                 "DO: przekaźniki 16 A AC-1 — oświetlenie 230 V z obwodu Qxx (zabezpieczenie wg E11); napędy: ZAŁ + KIER.",
                 "CH: wyjścia PWM 24 V (low-side), zasilanie mocy z zasilacza LZ; CCT = 2 kanały (CW/WW).",
                 "Moduły w VLAN 30 (IoT), adres IP z rezerwacji DHCP; konfiguracja ESPHome w repozytorium (git) u inwestora."]
        y = 76
        T(msp, "Uwagi:", 22, y, 2.0, "OPIS-B")
        for k, s in enumerate(notes):
            T(msp, "• " + s, 22, y - 3.2 - k * 2.6, 1.7)
        fn = L.OUT / f"{code}.dxf"
        doc.saveas(str(fn))
        out.append((fn, sh.window))
    return out


if __name__ == "__main__":
    res = {}
    for fn, win in build_typicals() + build_module_sheets():
        res[fn.stem] = {"dxf": str(fn), "window": win, "paper": "A3", "scale": 1}
        print(fn.name)
    wf = L.OUT / "windows.json"
    old = json.loads(wf.read_text()) if wf.exists() else {}
    old.update(res)
    wf.write_text(json.dumps(old, indent=1))
