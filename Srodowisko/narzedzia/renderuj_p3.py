# -*- coding: utf-8 -*-
"""Seria renderów koncepcji P3. renderuj_p3.py <podglad|final> [plik…] — uruchamia własne instancje Blendera 5.2 jedna po drugiej; istniejące pliki pomija, z --ponow nadpisuje."""
import os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import sciezki as S
BL = os.environ.get("BLENDER_PATH", str(Path.home() / "AppData/Local/Programs/Blender 5.2 LTS/blender-5.2.5-windows-x64/blender.exe"))
SERIA = [  # (plik, scena, kamera)
    ("01_W2_od_jadalni", "W2", "C1"), ("01_W3_od_jadalni", "W3", "C1"), ("02_W2_od_stolu", "W2", "C2"), ("02_W3_od_stolu", "W3", "C2"), ("03_W2_od_zlewu", "W2", "C3"), ("03_W3_od_zlewu", "W3", "C3"),
    ("04_W2_zaslona_zsunieta", "W2", "C4"), ("04_W3_zaslona_zsunieta", "W3", "C4"), ("05_W2_zaslona_rozsunieta", "W2_zaslona", "C4"), ("05_W3_zaslona_rozsunieta", "W3_zaslona", "C4"),
    ("06_A_kuchnia_i_schody", "W2", "V02"), ("06_B_kuchnia_i_schody", "W2B", "V02"), ("07_A_calosc", "W2", "V01"), ("07_B_calosc", "W2B", "V01"), ("08_A_elewacja", "W2", "E1"), ("08_B_elewacja", "W2B", "E1"), ("08_A_elewacja_otwarta", "wszystko_otw", "E1"),
    ("09_A_na_wprost", "W2", "V03"), ("09_B_na_wprost", "W2B", "V03"), ("10a_drzwi_zamkniete", "W2", "D1"), ("10b_drzwi_45", "spiz45", "D1"), ("10c_drzwi_otwarte_piekarnik_otwarty", "praca", "D1"),
    ("11_A_kacik", "W2", "K1"), ("11_B_kacik", "W2B", "K1"), ("12a_robot_jadalnia", "robot_wyj", "R1"), ("12b_robot_wyjazd", "robot_wyj", "R2"), ("13_panel", "W2", "T1"), ("14_lampy", "W2", "L1"),
    ("15_rzut_W2", "W2", "P1"), ("15_rzut_W3", "W3", "P1"), ("16_A_wieczor", "W2", "N1"), ("16_B_wieczor", "W2B", "N1"), ("17_spizarnia_blat", "W2", "V08"), ("17b_spizarnia_regal", "W2", "V09"), ("18_szuflady", "W2_szuflady", "C3"),
    ("19_lodowka_jak_P2", "W2", "F1"), ("19_lodowka_wsunieta_L", "W2L", "F1")]
if __name__ == "__main__":
    pon = "--ponow" in sys.argv                                              # --ponow: wskazane pliki renderuje od nowa (nadpisuje)
    tryb, wyb = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith("--")]
    kat = S.WYJ["viz"] if tryb == "final" else S.WYJ["rob"] / "podglad"
    kat.mkdir(parents=True, exist_ok=True)
    par = ["--s", "170", "--w", "2100"] if tryb == "final" else ["--s", "40", "--w", "1100", "--szybko"]
    for n, sc, kam in SERIA:
        if wyb and not any(n.startswith(w) for w in wyb) or (kat / f"{n}.png").exists() and not pon:
            continue
        t = time.time()
        p = list(par)
        if tryb == "final" and n in ("01_W2_od_jadalni", "01_W3_od_jadalni", "06_B_kuchnia_i_schody"):
            p += ["--blend", str(S.WYJ["viz"] / f"Koncepcja_P3_{sc}.blend")]
        r = subprocess.run([BL, "-b", "--factory-startup", "-P", str(Path(__file__).parent / "blender" / "render_p3.py"), "--", str(S.WYJ["rob"] / f"scena_{sc}"), str(kat), kam, "--nazwa", n, *p], capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok = (kat / f"{n}.png").exists()
        print(f"{'OK ' if ok else 'BŁĄD'} {n} {time.time() - t:.0f} s", flush=True)
        if not ok or "Traceback" in r.stdout + r.stderr:
            print("\n".join((r.stdout + r.stderr).splitlines()[-25:]), flush=True)
