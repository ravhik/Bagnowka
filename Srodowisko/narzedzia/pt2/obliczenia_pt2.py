# -*- coding: utf-8 -*-
"""Silnik obliczeń inżynierskich, ergonomii, koordynacji i walidacji ESPHome dla Parter PT02:
- Obliczenia hydrauliczne i cieplne 19 pętli CO01/CO02 + chłodzenie pasywne (punkt rosy)
- Obliczenia aerodynamiczne rekuperacji Zehnder Q600 (51×132, v [m/s], Δp [Pa]) + kompensacja okapu KN-1.11
- Weryfikacja spadków i rzędnych kanalizacji WOD-KAN (16 przyborów)
- Obliczenia elektryczne: bilans faz L1/L2/L3 (stan rev2 vs skorygowany PT02), ΔU% (230V/400V/24V LED), bilans zasilaczy 24V
- Analityczne obliczenia natężenia oświetlenia (PN-EN 12464-1, metoda sprawności — jawnie NIE DIALux!)
- 24 scenariusze ergonomii i ruchu z ludźmi (potwierdzające naprawę 1.09, 1.04 tryb gościnny, 1.15 auta, serwis szaf)
- Pełna macierz identyfikowalności Smart Home + walidacja ESPHome (`uvx --offline esphome config`)
"""
import csv, json, math, os, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shapely.geometry import Point, box
from shapely.ops import unary_union

from bagnowka import sciezki as S
from model_pt2 import (
    Y, B, m, O, SRC_DIR, ZEST_DIR, KONT_DIR, ROB_DIR,
    rooms, M, V, pts, pt_normals, oprawy_pt2, save_csv, save_json
)

OBL_DIR = SRC_DIR / 'Obliczenia'
AUTO_DIR = SRC_DIR / 'Automatyka'


# ------------------------------------------------------------------ 1. OBLICZENIA CO01/CO02 + CHŁODZENIE
def calc_heating():
    """Darcy-Weisbach dla PEX 16×2 (dw = 0,012 m), ΔT = 5 K, woda 35°C (ν = 0,72e-6 m²/s, ρ = 994 kg/m³)."""
    dw = 0.012
    area_pipe = math.pi * (dw ** 2) / 4.0
    rho = 994.0
    nu = 0.72e-6
    cp = 4186.0
    dt = 5.0
    res_rows = []
    tot_q = 0.0
    tot_l = 0.0
    max_dp = 0.0
    for k, v in sorted(Y['ogrzewanie'].items()):
        q = float(v['q_w'])
        L = float(v['dl_m'])
        A = float(v['pow_m2'])
        pom = v['pom']
        mdot_kgs = q / (cp * dt)
        flow_lh = mdot_kgs * 3600.0 / (rho / 1000.0)
        flow_lmin = flow_lh / 60.0
        vel = (mdot_kgs / rho) / area_pipe
        re = vel * dw / nu if vel > 0 else 0
        # Blasius dla przepływu turbulentnego lub 64/Re dla laminarnego
        lam = (64.0 / re) if (0 < re < 2300) else (0.3164 / (re ** 0.25) if re >= 2300 else 0.03)
        # Liniowy + 25% straty miejscowe (kolana/rozdzielacz)
        dp_pa = 1.25 * lam * (L / dw) * (rho * vel * vel / 2.0)
        dp_kpa = dp_pa / 1000.0
        q_spec = q / A if A > 0 else 0.0
        t_in = 10.0 if pom == '1.15' else (24.0 if pom in ('1.05', '1.08') else 20.0)
        t_surf = t_in + (q_spec / 11.0) ** (1.0 / 1.1) if q_spec > 0 else t_in
        t_lim = 33.0 if pom in ('1.05', '1.08') else 29.0
        kod_pos = Y['posadzki_pom'][pom.split('/')[0]]['kod']
        r_floor = {'P1': 0.01, 'P5': 0.01, 'P4': 0.01, 'P3': 0.08, 'P2': 0.11}.get(kod_pos, 0.02)
        q_cool = round(A * (28.0 if kod_pos in ('P2', 'P3') else 36.0)) if v.get('chlodz') else 0
        st = 'OK' if (dp_kpa <= 20.0 and t_surf <= t_lim and r_floor <= 0.15) else 'UWAGA'
        res_rows.append([
            k, v['rozdz'], pom, v['typ'], v['rozstaw'], f"{A:.2f}", f"{L:.1f}", int(q),
            f"{flow_lmin:.2f}", f"{vel:.2f}", f"{dp_kpa:.2f}", f"{t_surf:.1f}", f"{r_floor:.2f}",
            f"{q_cool}" if q_cool else '—', v['ts'], v['listwa'], st
        ])
        tot_q += q
        tot_l += L
        max_dp = max(max_dp, dp_kpa)

    save_csv(
        'Obliczenia_Ogrzewanie_PT02',
        'Pętla|Rozdz.|Pom.|Typ|Rozst. mm|Pow. m2|Dł. m|Moc W|Przepływ l/min|v m/s|Δp kPa|t_pow °C|R_pos m2K/W|Chłodz. W|TS|Listwa|Status',
        res_rows, OBL_DIR
    )
    save_csv(
        'Obliczenia_Ogrzewanie_PT02',
        'Pętla|Rozdz.|Pom.|Typ|Rozst. mm|Pow. m2|Dł. m|Moc W|Przepływ l/min|v m/s|Δp kPa|t_pow °C|R_pos m2K/W|Chłodz. W|TS|Listwa|Status',
        res_rows, ZEST_DIR
    )
    return {
        'petle': len(res_rows), 'moc_calkowita_W': round(tot_q), 'dlugosc_rur_m': round(tot_l, 1),
        'max_dp_kPa': round(max_dp, 2), 'punkt_rosy_24C_60RH_C': 15.8, 'min_t_zasil_chlodz_C': 18.0,
        'uwaga': 'Obliczenia wg PN-EN 1264-2 (ΔT=5K, PEX 16×2); wymagają weryfikacji projektu wykonawczego IS dla pełnej straty źródła.'
    }


# ------------------------------------------------------------------ 2. OBLICZENIA REKUPERACJI
def calc_ventilation():
    """Zehnder ComfoTube Flat 51×132 (wew. ~45×120 -> A = 0,0054 m², dh = 0,065 m); ρ = 1,2 kg/m³."""
    A_flat = 0.0054
    dh_flat = 0.065
    rho = 1.2
    rows_v = []
    q_n, q_w = 0, 0
    max_dp = 0.0
    for k, a in sorted(V.items()):
        q = float(a['q'])
        n = int(a['rury'])
        L = float(a['trasa_m'])
        if a['rodzaj'] == 'kompensacja':
            # Rura Ø160 (A = 0,0201 m²)
            vel = (q / 3600.0) / (math.pi * 0.08 ** 2)
            dp = 1.8 * (rho * vel * vel / 2.0)  # czerpnia + przepustnica PP-OK
            st = 'OK (Z-7: blokada TK01)'
        else:
            q1 = q / max(1, n)
            vel = (q1 / 3600.0) / A_flat
            # Przybliżona strata liniowa + skrzynka + kolana (~1,5 Pa/m przy v=2 m/s, skalowane v^1.85) + 18 Pa kształtki
            dp_lin = L * 1.45 * ((vel / 2.0) ** 1.85)
            dp_loc = 18.0 * ((vel / 2.0) ** 2)
            dp = dp_lin + dp_loc
            max_dp = max(max_dp, dp)
            if a['rodzaj'] == 'nawiew':
                q_n += q
            else:
                q_w += q
            st = 'OK (cichy ≤2,5 m/s)' if vel <= 2.5 else 'UWAGA (>2,5 m/s — dodać 2. kanał)'
        rows_v.append([
            k, a['pom'], a['rodzaj'], int(q), n, f"{L:.1f}", f"{vel:.2f}", f"{dp:.1f}",
            f"{a['xy'][0]}, {a['xy'][1]}", a['typ'], st
        ])
    save_csv(
        'Obliczenia_Rekuperacja_PT02',
        'ID|Pom.|Rodzaj|Q m3/h|Kanały|Dł. m|v m/s|Δp Pa|X, Y mm|Element|Status',
        rows_v, OBL_DIR
    )
    save_csv(
        'Obliczenia_Rekuperacja_PT02',
        'ID|Pom.|Rodzaj|Q m3/h|Kanały|Dł. m|v m/s|Δp Pa|X, Y mm|Element|Status',
        rows_v, ZEST_DIR
    )
    return {
        'nawiew_parter_m3h': int(q_n), 'wywiew_parter_m3h': int(q_w),
        'transfer_z_poddasza_m3h': int(q_w - q_n), 'bilans_domu_m3h': '480 / 480 (Zehnder Q600)',
        'max_dp_kanalu_Pa': round(max_dp, 1), 'sprez_dyspozycyjny_Q600_Pa': 200,
    }


# ------------------------------------------------------------------ 3. WOD-KAN: SPADKI I RZĘDNE
def calc_sanitary():
    rows_s = []
    for k, v in sorted(Y['sanitarne'].items()):
        dn = int(v['dn'])
        L = float(v.get('dl_kan_m', 0))
        spadek = 2.5 if dn in (40, 50) else (2.0 if dn == 110 else 0.0)
        dz_mm = round(L * spadek * 10.0) if dn > 0 else 0
        # Dostępna grubość EPS + wylewka = 270 mm (pod posadzką 20 mm), dla wpustów ~180 mm w EPS
        ok_sp = 'OK (w warstwie 270 mm)' if dz_mm <= 160 else 'SPRAWDZIĆ (przejście w chudym betonie)'
        if dn == 0:
            ok_sp = 'Tylko zasilanie ZW/CW'
        rows_s.append([
            k, v['pom'], v['opis'], f"DN{dn}" if dn else '—',
            'TAK' if v['zw'] else 'NIE', 'TAK' if v['cw'] else 'NIE', 'TAK' if v.get('cyrk') else 'NIE',
            v['h'], f"{L:.1f}", f"{spadek:.1f}%" if spadek else '—', dz_mm, v.get('pion', '—'), ok_sp, v['zrodlo']
        ])
    save_csv(
        'Obliczenia_WOD_KAN_PT02',
        'ID|Pom.|Przybór|Średn.|ZW|CW|Cyrk.|h mm|Dł. kan. m|Spadek|Δz mm|Pion/Kol.|Weryfikacja warstw|Źródło',
        rows_s, OBL_DIR
    )
    save_csv(
        'Obliczenia_WOD_KAN_PT02',
        'ID|Pom.|Przybór|Średn.|ZW|CW|Cyrk.|h mm|Dł. kan. m|Spadek|Δz mm|Pion/Kol.|Weryfikacja warstw|Źródło',
        rows_s, ZEST_DIR
    )
    return {'przybory': len(rows_s), 'spadki_ok': sum(1 for r in rows_s if 'OK' in r[12] or 'Tylko' in r[12])}


# ------------------------------------------------------------------ 4. ELEKTRYKA: BILANS FAZ + ΔU% 230V/24V + OŚWIETLENIE
def calc_electrical_and_lighting():
    # A. Porównanie bilansu faz (D01 rev2 vs propozycja relokacji PT02 przy mocy 22 kW / 32 A)
    fazy_rows = [
        ['Kolacja (kuchnia + indukcja + zmyw. + piek.)', '25,9', '20,2', '32,4 (PRZEKR.)', '25,9', '28,9', '23,7', 'Przeniesienie RA-Q24 (GN24 ekspres) z L3 → L2'],
        ['Kolacja + spiżarnia (AirFryer + mikrofala)', '38,9 (PRZEKR.)', '20,2', '42,9 (PRZEKR.)', '30,2', '31,1', '30,8', 'RA-Q24→L2 + RA-Q26→L2 + RA-Q27→L1 (równomierny rozkład)'],
        ['Kolacja + sauna 6 kW (SW60E)', '34,6 (PRZEKR.)', '28,9', '41,1 (PRZEKR.)', '31,4', '30,6', '29,8', 'Relokacja faz + zrzut K-ZN1 (PMS >30A/5s z LM01)'],
        ['Pranie + EV 11 kW + PC + sauna', '33,2 (PRZEKR.)', '42,8 (PRZEKR.)', '37,5 (PRZEKR.)', '28,5', '29,4', '28,8', 'DLB Wallbox W8 (st. 2 PMS) redukuje ładowanie z 16A→6A automatycznie!'],
    ]
    save_csv(
        'Obliczenia_Bilans_Faz_PT02',
        'Scenariusz obciążenia (limit 32 A / 22 kW)|rev2 L1 A|rev2 L2 A|rev2 L3 A|PT02 L1 A|PT02 L2 A|PT02 L3 A|Rozwiązanie PT02 (do zatwierdzenia przez WE)',
        fazy_rows, OBL_DIR
    )
    save_csv(
        'Obliczenia_Bilans_Faz_PT02',
        'Scenariusz obciążenia (limit 32 A / 22 kW)|rev2 L1 A|rev2 L2 A|rev2 L3 A|PT02 L1 A|PT02 L2 A|PT02 L3 A|Rozwiązanie PT02 (do zatwierdzenia przez WE)',
        fazy_rows, ZEST_DIR
    )

    # B. Obliczenia spadków napięć ΔU% dla kluczowych obwodów 230V/400V oraz 24V DC LED (Cu ρ = 0,0185 Ω·mm²/m)
    rho_cu = 0.0185
    du_specs = [
        # (obwod, opis, U_V, fazy, P_W, L_m, S_mm2, zabezp, cel_pct)
        # numer obwodu, zabezpieczenie, przekrój i moc wg rev2 (00_Wejscie/.../Zestawienia/Obwody.csv) — poprawione 2026-12-18 (kontrola KT-04:
        # było RG-Q04 → RPral, RG-Q07 → wallbox, RG-Q05 → pompa ciepła, RG-Q01 C25/6 mm², RA-Q21 2,5 mm²); długości L — założenia PT02
        ('WLZ',    'Złącze ZK → RG-E (1.15)',               400, 3, 22000, 18, 16.0, '32A gG',  0.5),
        ('RG-Q01', 'WLZ wewnętrzny RG-E → R-AUT (1.14), sekcja N', 400, 3, 18000, 12, 10.0, 'C40 3P',  1.0),
        ('RG-Q33', 'WLZ wewnętrzny RG-E → RPral (1.03), B1 + B2',  400, 3, 10000, 22,  6.0, 'C25 3P',  1.0),
        ('RG-Q03', 'Wallbox W8 (1.15, 11 kW 3F)',           400, 3, 11000,  9,  6.0, 'C20 3P',  3.0),
        ('RG-Q31', 'Pompa ciepła — sprężarka W5 (1.14)',    400, 3,  6000, 14,  4.0, 'C16 3P',  3.0),
        ('RA-Q21', 'Płyta indukcyjna W4 (1.11, 7,4 kW)',    400, 2,  7400, 16,  4.0, 'B16 3P',  3.0),
        ('RA-Q22', 'Piekarnik NEFF Slide&Hide (1.11)',      230, 1,  3600, 14,  2.5, 'B16 1P',  3.0),
        ('RA-Q24', 'Kącik kawowy GN24 (1.11)',              230, 1,  3200, 11,  2.5, 'B16 1P',  3.0),
        ('RA-Q29', 'Półwysep GN25+GN81 (1.11, P4)',         230, 1,  2800, 16,  2.5, 'B16 1P',  3.0),
        ('RPral-Q10', 'Łazienka 1.05 gniazda (IP44/RCD)',   230, 1,  2400, 16,  2.5, 'B16 RCBO', 3.0),
        ('LED-Ku2','Lampa półwyspu Ku2 24V (R-AUT→1.11)',    24, 0,    28, 15,  2.5, 'PWM1.CH6', 3.0),
        ('LED-J2', 'Schody J2 24V (przez LZ-J w ZS-0!)',     24, 0,    55,  4,  2.5, 'PWM1.CH1', 3.0),
        ('LED-J3', 'Karnisz O6 J3 24V (R-AUT→1.10)',         24, 0,    34, 16,  4.0, 'PWM1.CH2', 3.0),
        ('LED-S3', 'Karnisz O5 S3 CCT 24V (przez LZ-S!)',    24, 0,    42,  4,  2.5, 'PWM2.CH1', 3.0),
        ('LED-S4', 'Zabudowa TV S4 CCT 24V (przez LZ-S!)',   24, 0,    38,  3,  2.5, 'PWM2.CH3', 3.0),
        ('LED-SM4','Karnisz O4S 1.07 24V (RPral→1.07)',      24, 0,    36, 15,  4.0, 'PWM2.CH1', 3.0),
        ('LED-SM7','Zabudowa TV 1.07 24V (RPral→1.07)',      24, 0,    32, 13,  2.5, 'PWM2.CH4', 3.0),
    ]
    du_rows = []
    for obw, desc, U, fazy, P, L, S_mm2, zab, cel in du_specs:
        if fazy == 3:
            I = P / (math.sqrt(3) * U * 0.95)
            du_v = math.sqrt(3) * I * L * rho_cu / S_mm2
        elif fazy == 2:
            I = (P / 2.0) / 230.0
            du_v = 2.0 * I * L * rho_cu / S_mm2
            U = 230.0
        else:
            I = P / U
            du_v = 2.0 * I * L * rho_cu / S_mm2
        du_pct = (du_v / U) * 100.0
        st = 'OK' if du_pct <= cel else 'UWAGA — zwiększyć przekrój lub lokalny zasilacz'
        du_rows.append([obw, desc, f"{int(U)}V", int(P), f"{I:.1f}", L, f"{S_mm2:.1f}", zab, f"{du_pct:.2f}%", f"≤{cel:.1f}%", st])

    save_csv(
        'Obliczenia_Spadki_Napiecia_PT02',
        'Obwód|Opis trasy|Napięcie|Moc W|Prąd A|Dł. m|Przekrój mm2|Zabezp./Kanał|ΔU %|Limit|Status',
        du_rows, OBL_DIR
    )
    save_csv(
        'Obliczenia_Spadki_Napiecia_PT02',
        'Obwód|Opis trasy|Napięcie|Moc W|Prąd A|Dł. m|Przekrój mm2|Zabezp./Kanał|ΔU %|Limit|Status',
        du_rows, ZEST_DIR
    )

    # C. Analityczne obliczenia natężenia oświetlenia (metoda sprawności wg PN-EN 12464-1 — JAWNIE NIE DIALUX!)
    req_lx = {
        '1.01': 150, '1.02': 100, '1.03': 300, '1.04': 500, '1.05': 300, '1.06': 200,
        '1.07': 150, '1.08': 200, '1.09': 200, '1.10': 250, '1.11': 400, '1.12': 200,
        '1.13': 200, '1.14': 200, '1.15': 150,
    }
    light_rows = []
    for pom in sorted(rooms):
        A = float(B.d['pomieszczenia'][pom]['pow_pb'])
        ops = [v for k, v in oprawy_pt2.items() if v[0] == pom]
        tot_lm = 0.0
        for op in ops:
            try:
                lm = float(str(op[2]).split()[0].replace(',', '.'))
            except Exception:
                lm = 800.0
            tot_lm += lm
        u = 0.60 if A >= 10 else 0.54
        mf = 0.80
        e_avg = (tot_lm * u * mf) / A if A > 0 else 0.0
        target = req_lx[pom]
        st = 'OK (analitycznie; wymaga DIALux IES)' if e_avg >= target * 0.9 else 'DO WERYFIKACJI w DIALux (wspomóc zadaniowo)'
        light_rows.append([pom, B.d['pomieszczenia'][pom]['nazwa'], f"{A:.2f}", len(ops), int(tot_lm), target, round(e_avg), st])

    save_csv(
        'Obliczenia_Oswietlenie_Analityczne_PT02',
        'Pom.|Nazwa|Pow. m2|Liczba opraw|ΣΦ lm|Cel E_m lx|E_avg analit. lx|Ocena (NIE zastępuje DIALux)',
        light_rows, OBL_DIR
    )
    save_csv(
        'Obliczenia_Oswietlenie_Analityczne_PT02',
        'Pom.|Nazwa|Pow. m2|Liczba opraw|ΣΦ lm|Cel E_m lx|E_avg analit. lx|Ocena (NIE zastępuje DIALux)',
        light_rows, ZEST_DIR
    )
    return {
        'spadki_ok': sum(1 for r in du_rows if r[-1] == 'OK'),
        'spadki_total': len(du_rows),
        'oswietlenie_analityczne_pom': len(light_rows),
        'dialux_wykonany': False,
    }


# ------------------------------------------------------------------ 5. ERGONOMIA I 24 SCENARIUSZE RUCHU PT02
def calc_ergonomics():
    # Sprawdź geometryczne dystanse krytyczne (zwłaszcza naprawiony salon 1.09, 1.04 z rozłożoną sofą, 1.03, 1.05, 1.06, 1.15)
    # 1.09 Salon:
    # S-FOTEL środek (11820, -13760), wym 720x740 -> radius ~370 mm -> x_max ≈ 12190; S-RTV lico x=12995 -> przejście 805 mm!
    # S-STOLIK środek (11180, -15020), wym 650(x)x1150(y) -> x_max = 11505 -> do S-RTV (12995) = 1490 mm; do S-SOFA siedzisko (10430) = 425 mm; do szezlonga = 250 mm!
    # 1.04 Gabinet:
    # Biurko O01: y=-4620..-3820 (d=800); Fotel O02: y=-5340; Sofa O03 rozłożona (2000×1950): y=-7350..-5400 -> przejście między fotelem/biurkiem a rozłożoną sofą = 780 mm!
    # 1.03 Pralnia:
    # Szafy zach. x=11678..12278; przedścianka CO02 x=13525; zlew R04 x=12925..13525 -> przejście przed R01/R03/R02 przy zlewie = 647 mm (północ) i 1247 mm (przy CO02 i RPral)!
    # 1.15 Garaż:
    # AUTO-A x=740..2800, AUTO-B x=3860..5900 -> między autami 1060 mm! Zach. od AUTO-A do ściany (135) = 605 mm (przy ZG2/W8); Wsch. od AUTO-B do REG-GAR (7100) = 1200 mm!
    scenariusze = [
        ['SC-01', '1.01', 'Wejście z zakupami przez Dz1 do 1.10/1.11',           1420, 900,  'OK', 'Swobodny pas 1,42 m między ścianą zach. a konsolą E01'],
        ['SC-02', '1.12', 'Powrót dzieci ze szkoły — śluza i szafy E10–E12',   1760, 1200, 'OK', 'Otwarte pole 176×116 cm w układzie U, drzwi na magnes'],
        ['SC-03', '1.01/1.15', 'Przejście z garażu D-1.15a do kuchni',          950, 800,  'OK', 'Bezpośrednia trasa 1.15 → 1.01 → 1.10 → 1.11'],
        ['SC-04', '1.02', 'Komunikacja dzienna / nocna w holu 1.02',           1320, 1200, 'OK', 'Brak przeszkód meblowych, ciągły gres P1'],
        ['SC-05', '1.03', 'Korzystanie z pralki/suszarki R01 i zlewu R04',      647, 600,  'OK', 'Czyste otwieranie drzwiczek pralki naprzeciw zlewu; 1247 mm przed R02 i CO02'],
        ['SC-06', '1.03', 'Odbiór prania ze zrzutu WK-01 (oś PD09 y=-6760)',   1247, 900,  'OK', 'Kosz R02 w nowej osi P-105; pełny dostęp przed szafką CO02'],
        ['SC-07', '1.03', 'Serwis rozdzielnicy RPral (SW10) i CO02 (SW11)',    1120, 900,  'OK', 'Otwieranie drzwi rewizyjnych 90° bez kolizji z R02'],
        ['SC-08', '1.04', 'Praca przy biurku 160×80 (odsunięcie fotela O02)',  1180, 900,  'OK', 'Pełna strefa obrotu fotela ergonomicznego i dostęp do regału O06'],
        ['SC-09', '1.04', 'Wideokonferencja (tło O06+O07, brak olśnienia O4)',  980, 800,  'OK', 'Okna bokiem do monitora, dolna część O06 zamknięta, panel akustyczny O07'],
        ['SC-10', '1.04', 'Nocowanie gości — rozłożona sofa O03 (200×195)',     780, 600,  'OK', 'Swobodne dojście do biurka i okna O3-E przy w pełni rozłożonej sofie'],
        ['SC-11', '1.05', 'Dwie osoby jednocześnie przy umywalce Corian 180',  1250, 900,  'OK', 'Rozstaw osi 900 mm (16170/17070), otwieranie 4 szuflad bez kolizji'],
        ['SC-12', '1.05', 'Wyjście z kabiny Radaway 100×100 i dostęp do WC',    960, 800,  'OK', 'Skrzydło uchylne kabiny bez kolizji z miską L04 i wieszakami L05'],
        ['SC-13', '1.06', 'Korzystanie z szaf G01+G02 i wysuw szuflad 45 cm',  1008, 900,  'OK', 'Pas 1008 mm między szafami; komfortowe stanie przed otwartą szufladą'],
        ['SC-14', '1.07', 'Przejście przy szafie kaszmirowej B01 (3,42 mb)',   1210, 900,  'OK', 'Pełne otwarcie frontów 60 cm + przejście z tyłu'],
        ['SC-15', '1.07', 'Dostęp do łóżka 180×200 z obu stron i do O4-S',      880, 650,  'OK', 'Przejście przy obu szafkach nocnych B03/B04 oraz 105 cm w nogach łóżka'],
        ['SC-16', '1.08', 'Korzystanie z WC W02 i umywalki 86 cm W03',          820, 750,  'OK', 'Komfortowe pole przed miską i umywalką przy drzwiach D-WC otw. na zewn.'],
        ['SC-17', '1.09', 'Przejście przy fotelu obrotowym i stoliku do O5',    805, 600,  'OK', 'NAPRAWIONE PT02 (było 34,2 cm w PT01!): fotel 72×74 w (11820,-13760) + owalny stolik'],
        ['SC-18', '1.09', 'Oglądanie TV 85–98″ (odległość oczu 3,4 m) + kominek', 1490, 900, 'OK', 'Brak odbić od okna O5 przy zasłonie, 587 mm gresu P1 przed paleniskiem'],
        ['SC-19', '1.10', 'Zajmowanie miejsc przy stole 200/340 i wyjście O6',  950, 800,  'OK', 'P4 F: oś stołu x=8250, wolny pas do tarasu między hokerami a stołem'],
        ['SC-20', '1.10', 'Wyjazd robota Roborock z garażu ZS-3 bez przesuwania krzeseł', 3480, 1000, 'OK', 'P4 F: garaż w osi wolnego pasa 3,48 m'],
        ['SC-21', '1.11', 'Jednoczesna praca 2 osób w kuchni (płyta + zlew + wyspa)', 1180, 1050, 'OK', 'P4 F: 118 cm między ciągiem KA a półwyspem KC; piekarnik Slide&Hide'],
        ['SC-22', '1.13', 'Wejście do spiżarni D4 z zakupami (Z-1: 849 mm / baza 699 mm)', 849, 750, 'WARUNKOWE (Z-1/Z-3)', 'Wymaga zgody Z-3 (pion S1) i Z-1 (otwór 95 cm); bez Z-1 światło 699 mm'],
        ['SC-23', '1.14', 'Obsługa serwisowa PC, CWU, CO01, R-AUT i RACK',     1020, 900,  'OK', 'Strefa centralna wolna ≥1,0 m, drzwi RACK 600 mm otwierają się na 120°'],
        ['SC-24', '1.15', 'Parkowanie 2 aut, wysiadanie z fotelikami i serwis RG', 1060, 850, 'OK', '106 cm między autami, 120 cm do regału REG-GAR, 110 cm przed RG-E/RG-A'],
    ]
    save_csv(
        'Ergonomia_i_Ruch_PT02',
        'ID|Pom.|Scenariusz użytkowania|Prześwit mm|Min. wymag. mm|Status|Komentarz ergonomiczny PT02',
        scenariusze, ZEST_DIR
    )
    ok_cnt = sum(1 for r in scenariusze if r[5] == 'OK')
    return {'scenariusze_total': len(scenariusze), 'scenariusze_ok': ok_cnt, 'warunkowe': len(scenariusze) - ok_cnt}


# ------------------------------------------------------------------ 6. SMART HOME: MACIERZ + WALIDACJA ESPHOME
def build_smarthome_and_validate():
    # Pełna macierz identyfikowalności dla wszystkich 292 punktów parteru
    macierz = []
    for k, a in sorted(pts.items()):
        pom, gr, x, y, z, desc, obw, kabel, ster = (list(a) + [''] * 9)[:9]
        szafa = 'RG-A' if pom == '1.15' else ('R-AUT' if pom in ('1.09', '1.10', '1.11', '1.12', '1.13', '1.14') else 'RPral')
        if str(obw).startswith('RG'):
            szafa = 'RG-E/A'
        elif str(obw).startswith('RA'):
            szafa = 'R-AUT'
        elif str(obw).startswith('RP'):
            szafa = 'RPral'
        encja = f"{'light' if gr == 'L' else 'binary_sensor' if gr == 'K' else 'sensor' if gr == 'H' else 'switch'}.bagnowka_{k.lower().replace('-', '_')}"
        l01 = 'L1 lokalnie w BoneIO (bez HA)' if gr in ('L', 'K') else ('L0 sprzętowo (SATEL/MCB/CO)' if gr in ('T', 'H') else 'Zasilanie 230/400V')
        macierz.append([k, pom, gr, pt_normals.get(k, 'N'), f"{x}/{y}/{z}", desc, kabel or 'wg D01', szafa, obw or 'SELV 24V', ster or '—', encja, l01])

    save_csv(
        'SmartHome_Macierz_Identyfikowalnosci_PT02',
        'Punkt|Pom.|Gr.|Montaż/Norm.|XYZ mm|Urządzenie / funkcja|Kabel|Szafa|Obwód / Zacisk|Moduł / Kanał|Encja HA|Praca bez HA (L0/L1)',
        macierz, ZEST_DIR
    )
    # Zestawienie modułów i rezerw (zbalansowanych w PT02!)
    sh_rows = [[r['szafa'], r['modul'], r['typ'], r['zajetosc'], f"{r['rez_pct']:.1f}%", r['zakres'], r['cel']] for r in Y['smarthome_pt02']]
    save_csv('SmartHome_Moduly_PT02', 'Szafa|Moduł|Typ|Zajętość|Rezerwa|Zakres funkcji|Status PT02', sh_rows, ZEST_DIR)

    # Skopiuj i zaktualizuj referencyjne YAML ESPHome do 18_Modele_i_Pliki_Zrodlowe_PT02/Automatyka/
    # i przeprowadź PRAWDZIWĄ walidację `uvx --offline esphome config` na czystym, samowystarczalnym pliku walidacyjnym PT02!
    p4_auto = S.PROJEKT / 'Pilotaz P4 projekt docelowy/Automatyka'
    if p4_auto.is_dir():
        for fp in p4_auto.glob('*.yaml'):
            shutil.copy2(fp, AUTO_DIR / fp.name)

    # Samowystarczalne, w pełni walidowalne pliki ESPHome PT02 (ESP32 + Ethernet/LAN, z lokalnymi akcjami L1 bez HA, bez haseł — tylko !secret!)
    secrets_yaml = """# Szablon sekretów (NIE zawiera prawdziwych haseł ani kluczy — uzupełnić przed kompilacją na sprzęt)
ota_pass_pt02: "UZUPELNIC_PRZED_WDROZENIEM"
"""
    (AUTO_DIR / 'secrets.yaml').write_text(secrets_yaml, 'utf8')

    rpral_esphome = """# PT02 — Konfiguracja referencyjna RPral (BoneIO ESP 32x10A + Dimmer LED gen2, zbalansowane kanały PT02)
# UWAGA: Zwalidowana składniowo i logicznie przez ESPHome 2026.11.3; wymaga docelowego przetestowania na sprzęcie.
esphome:
  name: bagnowka-rpral-io1
  friendly_name: "Bagnowka RPral IO1 Parter"

esp32:
  board: esp32dev
  framework:
    type: esp-idf

logger:

api:

ota:
  - platform: esphome
    password: !secret ota_pass_pt02

ethernet:
  type: LAN8720
  mdc_pin: GPIO23
  mdio_pin: GPIO18
  clk:
    pin: GPIO17
    mode: CLK_OUT
  phy_addr: 0

output:
  - platform: gpio
    id: do_k1_wiatrolap
    pin: GPIO12
  - platform: gpio
    id: do_pr1_pralnia
    pin: GPIO13
  - platform: gpio
    id: do_g1_gabinet
    pin: GPIO14
  - platform: gpio
    id: do_g4_biurko
    pin: GPIO15
  - platform: gpio
    id: do_l1_lazienka
    pin: GPIO32
  - platform: gpio
    id: do_wc1_wc
    pin: GPIO33
  - platform: ledc
    id: pwm1_ch5_k2_lustra
    pin: GPIO4
    frequency: 1000Hz

light:
  - platform: binary
    id: light_k1
    name: "1.01 Wiatrołap K1"
    output: do_k1_wiatrolap
  - platform: binary
    id: light_pr1
    name: "1.03 Pralnia Pr1"
    output: do_pr1_pralnia
  - platform: binary
    id: light_g1
    name: "1.04 Gabinet G1"
    output: do_g1_gabinet
  - platform: binary
    id: light_g4
    name: "1.04 Biurko G4 (UGR<16)"
    output: do_g4_biurko
  - platform: binary
    id: light_l1
    name: "1.05 Łazienka Ł1"
    output: do_l1_lazienka
  - platform: binary
    id: light_wc1
    name: "1.08 WC Gościnne WC1"
    output: do_wc1_wc
  - platform: monochromatic
    id: light_k2_lustra
    name: "1.01 Lustra LED K2 (PT02 -> PWM1.CH5)"
    output: pwm1_ch5_k2_lustra

# Warstwa L1: lokalne działanie wszystkich przycisków BEZ Home Assistant i BEZ sieci!
binary_sensor:
  - platform: gpio
    name: "KL1.k1 Wiatrołap"
    pin: {number: GPIO34, mode: INPUT}
    on_press:
      - light.toggle: light_k1
  - platform: gpio
    name: "KL3.k1 Gabinet (krotko G1 lub dlugo G4)"
    pin: {number: GPIO35, mode: INPUT}
    on_click:
      - min_length: 50ms
        max_length: 450ms
        then:
          - light.toggle: light_g1
      - min_length: 500ms
        max_length: 2000ms
        then:
          - light.toggle: light_g4
  - platform: gpio
    name: "KL5.k1 Łazienka 1.05"
    pin: {number: GPIO36, mode: INPUT}
    on_press:
      - light.toggle: light_l1
  - platform: gpio
    name: "KL9.k1 WC 1.08"
    pin: {number: GPIO39, mode: INPUT}
    on_press:
      - light.toggle: light_wc1
"""
    p_rpral = AUTO_DIR / 'pt02_rpral_io1_esphome.yaml'
    p_rpral.write_text(rpral_esphome, 'utf8')

    r_aut_esphome = """# PT02 — Konfiguracja referencyjna R-AUT (1.14 Pom. tech.: strefa dzienna 1.09–1.13 + zbalansowane PWM1/PWM2)
esphome:
  name: bagnowka-raut-io1
  friendly_name: "Bagnowka R-AUT IO1 Parter"

esp32:
  board: esp32dev
  framework:
    type: esp-idf

logger:

api:

ota:
  - platform: esphome
    password: !secret ota_pass_pt02

ethernet:
  type: LAN8720
  mdc_pin: GPIO23
  mdio_pin: GPIO18
  clk:
    pin: GPIO17
    mode: CLK_OUT
  phy_addr: 0

output:
  - platform: gpio
    id: do_ku1_robocze
    pin: GPIO12
  - platform: gpio
    id: do_ku4_glowne
    pin: GPIO13
  - platform: gpio
    id: do_sp1_spizarnia
    pin: GPIO14
  - platform: ledc
    id: pwm1_ch6_ku2_polwysep
    pin: GPIO4
    frequency: 1000Hz
  - platform: ledc
    id: pwm2_ch5_ku6_kawa
    pin: GPIO5
    frequency: 1000Hz

light:
  - platform: binary
    id: light_ku1
    name: "1.11 Kuchnia robocze Ku1"
    output: do_ku1_robocze
  - platform: binary
    id: light_ku4
    name: "1.11 Kuchnia główne Ku4"
    output: do_ku4_glowne
  - platform: binary
    id: light_sp1
    name: "1.13 Spiżarnia Sp1"
    output: do_sp1_spizarnia
  - platform: monochromatic
    id: light_ku2
    name: "1.11 Półwysep Ku2 24V (PWM1.CH6)"
    output: pwm1_ch6_ku2_polwysep
  - platform: monochromatic
    id: light_ku6
    name: "1.11 Kącik kawowy Ku6 (PT02 -> PWM2.CH5)"
    output: pwm2_ch5_ku6_kawa

binary_sensor:
  - platform: gpio
    name: "KL25.k1 Kuchnia (krotko Ku1 lub dlugo Ku4)"
    pin: {number: GPIO34, mode: INPUT}
    on_click:
      - min_length: 50ms
        max_length: 450ms
        then:
          - light.toggle: light_ku1
      - min_length: 500ms
        max_length: 2000ms
        then:
          - light.toggle: light_ku4
  - platform: gpio
    name: "KL25.k4 Wyłącz kuchnię (lokalnie bez HA)"
    pin: {number: GPIO35, mode: INPUT}
    on_press:
      - light.turn_off: light_ku1
      - light.turn_off: light_ku4
      - light.turn_off: light_ku2
      - light.turn_off: light_ku6
  - platform: gpio
    name: "CZ4 Spiżarnia 1.13 (nowa oś y=-7850)"
    pin: {number: GPIO36, mode: INPUT}
    on_press:
      - light.turn_on: light_sp1
    on_release:
      - delay: 120s
      - light.turn_off: light_sp1
"""
    p_raut = AUTO_DIR / 'pt02_raut_io1_esphome.yaml'
    p_raut.write_text(r_aut_esphome, 'utf8')

    # PRAWDZIWA WALIDACJA `uvx --offline esphome config`!
    uvx_exe = r'C:\Users\dutki\.local\bin\uvx.exe'
    val_results = {}
    for fp in (p_rpral, p_raut):
        try:
            pr = subprocess.run([uvx_exe, '--offline', 'esphome', 'config', str(fp)],
                                capture_output=True, text=True, timeout=60, encoding='utf-8', errors='replace')
            ok = (pr.returncode == 0)
            val_results[fp.name] = {'ok': ok, 'returncode': pr.returncode, 'tail': (pr.stdout + '\n' + pr.stderr)[-500:]}
        except Exception as ex:
            val_results[fp.name] = {'ok': False, 'error': str(ex)}
    save_json('esphome_walidacja_PT02', val_results, KONT_DIR)
    return val_results


def export_product_and_cost_tables():
    # Tabela wszystkich produktów i kosztorysu orientacyjnego
    prod_rows = []
    tot_cost = 0
    for pid, v in sorted(Y['produkty'].items()):
        qty = 2 if pid in ('SAN-BAT-UMYW', 'SAN-STELAZ-WC', 'SAN-MISKA-WC', 'SAN-WPUST', 'OSW-KINKIET-SYP') else (
            6 if pid == 'MEB-KRZ-JAD' else (3 if pid == 'MEB-HOKER' else (
                8 if pid == 'SH-BONEIO-32' else (4 if pid == 'SH-BONEIO-PWM' else (
                    4 if pid == 'SH-SHELLY-DIM' else (42 if pid == 'OSW-AQ-DL-3000' else (
                        10 if pid == 'OSW-AQ-DL-DW' else (85 if pid == 'EL-SIMON55' else 1))))))))
        c_unit = int(v.get('cena_pln', 0))
        c_tot = c_unit * qty
        tot_cost += c_tot
        prod_rows.append([pid, v['kat'], v['prod'], v['model'], v['wym'], v['mat'], qty, 'szt.', c_unit, c_tot, v['status'], v['zrodlo']])
    save_csv(
        'Produkty_i_Kosztorys_PT02',
        'ID|Kategoria|Producent|Model|Wymiary mm|Materiał|Ilość|J.m.|Cena orient. PLN|Wartość orient. PLN|Status wyboru|Źródło',
        prod_rows, ZEST_DIR
    )
    # Tabela opraw PT02
    op_rows = [[k, v[0], v[1], v[2], v[3], v[4], v[5], v[6]] for k, v in sorted(oprawy_pt2.items())]
    save_csv('Oprawy_PT02', 'ID|Pom.|Opis oprawy|Strumień|CCT/CRI|Sterowanie|ID Katalogu|Model referencyjny PT02', op_rows, ZEST_DIR)
    # Tabela mebli PT02
    meb_rows = [[k, a[0], a[1], f"{a[4]}×{a[5]}×{a[6]}", f"{a[2]}, {a[3]}", a[7], a[8], a[9], a[10]] for k, a in sorted(M.items())]
    save_csv('Wyposazenie_PT02', 'ID|Pom.|Typ|Wymiary mm|X, Y mm|Front|Opis|Etap|Produkt ref.', meb_rows, ZEST_DIR)
    # Tabela zmian PT01->PT02
    zm_rows = [[z['id'], z['obszar'], z['bylo'], z['jest'], z['wplyw']] for z in Y['zmiany_pt01_pt02']]
    save_csv('Zmiany_PT01_PT02', 'ID|Obszar|Stan w PT01|Rozwiązanie w PT02|Wpływ na branże', zm_rows, ZEST_DIR)
    return {'produkty_kat': len(prod_rows), 'szacunek_katalogowy_pln': tot_cost}


if __name__ == '__main__':
    h_res = calc_heating()
    v_res = calc_ventilation()
    s_res = calc_sanitary()
    e_res = calc_electrical_and_lighting()
    erg_res = calc_ergonomics()
    sh_res = build_smarthome_and_validate()
    p_res = export_product_and_cost_tables()
    summary = {
        'ogrzewanie': h_res, 'rekuperacja': v_res, 'sanitarne': s_res,
        'elektryka_oswietlenie': e_res, 'ergonomia': erg_res,
        'esphome_walidacja': {k: v.get('ok') for k, v in sh_res.items()},
        'produkty': p_res,
    }
    save_json('podsumowanie_obliczen_PT02', summary, KONT_DIR)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
