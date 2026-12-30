# -*- coding: utf-8 -*-
"""Seria renderów projektu docelowego P4. renderuj_p4.py <podglad|final> [plik…] — uruchamia własne instancje Blendera 5.2 jedna po drugiej; istniejące pliki pomija, z --ponow nadpisuje."""
import os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import sciezki as S
BL = os.environ.get("BLENDER_PATH", str(Path.home() / "AppData/Local/Programs/Blender 5.2 LTS/blender-5.2.5-windows-x64/blender.exe"))
SERIA = [  # (plik, scena, kamera)
    ("01_kuchnia_od_jadalni", "F", "V01"), ("02_kuchnia_i_schody", "F", "V02"), ("03_wysoka_zabudowa", "F", "V03"), ("04_wejscie_do_kuchni", "F", "C1"), ("05_polwysep_bok_kamienny", "F", "W1"), ("06_polwysep_od_stolu", "F", "C2"), ("07_polwysep_od_zlewu", "F", "C3"),
    ("23_sciana_z_tabletem", "F", "TAB"),
    ("08_zaslona_zsunieta", "F", "C4"), ("09_zaslona_rozsunieta", "zaslona", "C4"), ("10_kacik_kawowy", "F", "K1"), ("11_lodowka_bez_zgody", "F", "F1"), ("11_lodowka_po_zgodzie", "Z", "F1"),
    ("12a_drzwi_zamkniete", "F", "D1"), ("12b_drzwi_w_polowie", "spiz45", "D1"), ("12c_spizarnia_i_piekarnik_otwarte", "praca", "D1"), ("13_przejscie_i_polki", "spiz", "S1"), ("14_panel_wlacznik", "F", "T1"),
    ("15a_modul_dzis", "F", "U1"), ("15b_modul_otwarty", "schody_otw", "U1"), ("15c_modul_pies", "P", "U1"), ("16a_elewacja", "F", "E1"), ("16b_elewacja_otwarta", "wszystko_otw", "E1"), ("16c_elewacja_pies", "P", "E1"),
    ("17a_robot_jadalnia", "robot_wyj", "R1"), ("17b_robot_wyjazd", "robot_wyj", "R2"), ("18_spizarnia_blat", "F", "V08"), ("19_spizarnia_regal", "F", "V09"), ("20_spizarnia_strefa_drzwi", "F", "V07"), ("20_szuflady", "szuflady", "C3"), ("21_wieczor_gotowanie", "F", "N1"), ("22_wieczor_kolacja", "F", "N2"), ("23_rzut", "F", "P1")]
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
        if tryb == "final" and n in ("01_kuchnia_od_jadalni", "15c_modul_pies"):
            p += ["--blend", str(S.WYJ["viz"] / f"Kuchnia_P4_{sc}.blend")]
        r = subprocess.run([BL, "-b", "--factory-startup", "-P", str(Path(__file__).parent / "blender" / "render_p4.py"), "--", str(S.WYJ["rob"] / f"scena_{sc}"), str(kat), kam, "--nazwa", n, *p], capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok = (kat / f"{n}.png").exists()
        print(f"{'OK ' if ok else 'BŁĄD'} {n} {time.time() - t:.0f} s", flush=True)
        if not ok or "Traceback" in r.stdout + r.stderr:
            print("\n".join((r.stdout + r.stderr).splitlines()[-25:]), flush=True)
