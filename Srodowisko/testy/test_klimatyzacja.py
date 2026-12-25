"""Klimatyzacja domu (P-207…P-210): kontrole tras i zgodność punktów elektrycznych z jednostkami."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "Srodowisko/narzedzia/pt2"), str(ROOT / "Srodowisko/narzedzia")]
import klimatyzacja as K


class TestKlimatyzacja(unittest.TestCase):
    def test_kontrole(self):
        self.assertEqual([q for q in K.kontrole() if not q[1]], [])

    def test_wykrywa_szafe(self):
        """Poprzednie położenie W2 wchodziło w szafę B01."""
        stare = K.J["W2"]["xy"]
        try:
            K.J["W2"]["xy"] = [14596, -10034]
            self.assertTrue([q for q in K.kontrole() if not q[1] and "szafy" in q[0]])
        finally:
            K.J["W2"]["xy"] = stare

    def test_punkty(self):
        pt = json.loads((K.C.BAZA / "punkty_parter_baza.json").read_text("utf8"))["punkty"]
        for k in ("W2", "W3"):
            self.assertLessEqual(abs(pt[k][2] - K.J[k]["xy"][0]) + abs(pt[k][3] - K.J[k]["xy"][1]), 20, k)
            self.assertEqual(pt[k][4], K.J[k]["h"])

    def test_zakres(self):
        self.assertEqual({j["pom"] for j in K.J.values()}, {"1.07", "1.10", "2.06"})


if __name__ == "__main__":
    unittest.main()
