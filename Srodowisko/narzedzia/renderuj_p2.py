# -*- coding: utf-8 -*-
"""Seria renderów P2. renderuj_p2.py <podglad|final> [plik…] — uruchamia własne instancje Blendera 5.2 jedna po drugiej; istniejące pliki pomija, z --ponow nadpisuje."""
import os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import sciezki as S
BL = os.environ.get("BLENDER_PATH", str(Path.home() / "AppData/Local/Programs/Blender 5.2 LTS/blender-5.2.5-windows-x64/blender.exe"))
SERIA = [  # (plik, scena, kamera)
    ("01_kuchnia_od_jadalni", "W1", "V01"), ("02_kuchnia_i_schody", "W1", "V02"), ("03_wysoka_zabudowa", "W1", "V03"), ("04_kacik_kawowy", "W1", "V04"), ("05_lodowka_otwarta", "lodowka", "V05"),
    ("06a_spizarnia_zamknieta", "W1", "V06"), ("06b_spizarnia_uchylona", "spiz45", "V06"), ("07_spizarnia_otwarta", "spiz", "V06"), ("08a_spizarnia_blat", "W1", "V08"), ("08b_spizarnia_regaly", "W1", "V09"),
    ("09_schody_zamkniete", "W1", "V10"), ("10_schody_otwarte", "schody_otw", "V10"), ("10b_schody_otwarte_na_wprost", "schody_otw", "V12"), ("11a_wieczor_gotowanie", "W1", "N1"), ("11b_wieczor_kolacja", "W1", "N2"), ("12a_rzut_W1", "W1", "P1"), ("12b_rzut_W2", "W2", "P1"),
    ("13a_robot_zamkniety", "W1", "V11"), ("13b_robot_serwis", "robot_otw", "V11"), ("13c_robot_wyjezdza", "robot_wyj", "V11"),
    ("W1_a_od_jadalni", "W1", "C1"), ("W2_a_od_jadalni", "W2", "C1"), ("W1_b_od_stolu", "W1", "C2"), ("W2_b_od_stolu", "W2", "C2"), ("W1_c_od_zlewu", "W1", "C3"), ("W2_c_od_zlewu", "W2", "C3"),
    ("W1_d_zaslona_zsunieta", "W1", "C4"), ("W2_d_zaslona_zsunieta", "W2", "C4"), ("W1_e_zaslona_rozsunieta", "W1_zaslona", "C4"), ("W2_e_zaslona_rozsunieta", "W2_zaslona", "C4"),
    ("E1_elewacja_zamknieta", "W1", "E1"), ("E2_elewacja_otwarta", "wszystko_otw", "E1"), ("W1_f_szuflady", "W1_szuflady", "C3"), ("W2_f_szuflady", "W2_szuflady", "C3")]
if __name__ == "__main__":
    pon = "--ponow" in sys.argv                                              # --ponow: wskazane pliki renderuje od nowa (nadpisuje)
    tryb, wyb = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith("--")]
    kat = S.WYJ["viz"] if tryb == "final" else S.WYJ["rob"] / "podglad"
    kat.mkdir(parents=True, exist_ok=True)
    par = ["--s", "200", "--w", "2400"] if tryb == "final" else ["--s", "40", "--w", "1100", "--szybko"]
    for n, sc, kam in SERIA:
        if wyb and not any(n.startswith(w) for w in wyb) or (kat / f"{n}.png").exists() and not pon:
            continue
        t = time.time()
        p = list(par)
        if tryb == "final" and n == "01_kuchnia_od_jadalni":
            p += ["--blend", str(S.WYJ["viz"] / "Kuchnia_P2_W1.blend")]
        if tryb == "final" and n == "W2_a_od_jadalni":
            p += ["--blend", str(S.WYJ["viz"] / "Kuchnia_P2_W2.blend")]
        r = subprocess.run([BL, "-b", "--factory-startup", "-P", str(Path(__file__).parent / "blender" / "render_p2.py"), "--", str(S.WYJ["rob"] / f"scena_{sc}"), str(kat), kam, "--nazwa", n, *p], capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok = (kat / f"{n}.png").exists()
        print(f"{'OK ' if ok else 'BŁĄD'} {n} {time.time() - t:.0f} s", flush=True)
        if not ok or "Traceback" in r.stdout + r.stderr:
            print("\n".join((r.stdout + r.stderr).splitlines()[-25:]), flush=True)
