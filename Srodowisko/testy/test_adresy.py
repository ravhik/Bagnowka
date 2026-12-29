"""Adresy sterowania parteru (P-211): bez powtórzeń, rezerwa modułów RPral >= 30 %, punkty 1.06 i 1.07 zgodne z syp_dane."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "narzedzia/pt2"))
import adresy
import syp_baza

RAZEM = {"DI": 32, "DO": 32, "CH": 8, "IN": 8}


class Adresy(unittest.TestCase):
    def setUp(self):
        self.p = json.loads(adresy.PUNKTY.read_text("utf8"))["punkty"]

    def test_bez_powtorzen(self):
        self.assertEqual(adresy.powtorzone(self.p), [])

    def test_powtorzenie_wykryte(self):
        self.p["KL6"][5] = "k1→IO2.DI03; k2→IO2.DI04"
        self.assertTrue(adresy.powtorzone(self.p))

    def test_obcy_punkt_na_wspolnej_linii(self):
        self.p["KL-Sp"][5] = "k1→IO1.DI01"                       # linia J1 należy do KL10, KL11 i KL25
        self.assertTrue(adresy.powtorzone(self.p))

    def test_rezerwa_rpral(self):
        z = {k: v for k, v in adresy.zajetosc(self.p).items() if k[0] == "RPral" and k[2] in RAZEM}
        self.assertGreaterEqual(len(z), 12)
        for k, n in z.items():
            self.assertLessEqual(n if isinstance(n, int) else len(n), 0.7 * RAZEM[k[2]], k)

    def test_sypialnia_w_bazie(self):
        n = syp_baza.tekst().encode("utf8")
        self.assertEqual(n, adresy.PUNKTY.read_bytes())
        self.assertEqual(n, (adresy.ROOT / "Srodowisko/dane/punkty_parter_baza.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
