"""Rzut otworów OT-1…3, wzmocnienia WZ-1 i decyzje P-215…P-217."""
import json
import sys
import unittest
from pathlib import Path

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "Srodowisko/narzedzia"), str(R / "Srodowisko/narzedzia/pt2")]
import cad_otwory as O
import cad_wzmocnienia as W
import cad_instalacje_dom as C

P = json.loads((R / "01_Baza_Domu/instalacje/punkty_parter_baza.json").read_text("utf8"))["punkty"]


class Otwory(unittest.TestCase):
    def test_strop_bez_kolizji(self):
        bledy, uwagi = O.kontrola()
        self.assertEqual(bledy, [])
        self.assertEqual(uwagi, [])

    def test_komplet_zaworow(self):
        we = C.Y("wentylacja_ac.yaml")["wentylacja"]
        opisy = " ".join(q[1] for q in O.otwory())
        self.assertEqual([k for k in we if k != "KN-1.11" and k not in opisy], [])

    def test_okap_jedna_os(self):
        s2 = next(q for q in O.otwory() if q[0] == "S2")
        self.assertEqual(tuple(s2[3:5]), tuple(C.OKAP))

    def test_wzmocnienia(self):
        self.assertEqual(W.kontrola(), [])

    def test_kl2_ts02_poza_drzwiami(self):
        r = C.otwory(0)["D-1.07"]["rect"]
        for k in ("KL2", "TS02"):
            self.assertFalse(r[0] - 60 < P[k][2] < r[2] + 60, k)

    def test_lampki_ze_sceny(self):
        self.assertEqual([P["GN84"][5], P["GN85"][5]], ["IO2.DO10", "IO2.DO11"])


if __name__ == "__main__":
    unittest.main()
