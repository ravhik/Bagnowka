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

    def test_trzy_osobne_uklady(self):
        """P-322: każda jednostka wewnętrzna ma własną zewnętrzną, własny obwód i inną fazę."""
        self.assertEqual({v["dla"] for v in K.Z.values()}, set(K.J))
        self.assertEqual(len({v["obwod"] for v in K.Z.values()}), 3)
        self.assertEqual(len({v["faza"] for v in K.Z.values()}), 3)

    def test_wykrywa_lamele(self):
        """Jednostka cofnięta w pole lameli ma dać błąd."""
        v = K.Z["AC-W2"]
        stare = v["box"]
        try:
            v["box"] = [18300, -10850, 18585, -9981]
            self.assertTrue([q for q in K.kontrole() if not q[1] and "lamelami" in q[0]])
        finally:
            v["box"] = stare

    def test_wykrywa_za_maly_otwor(self):
        o = K.D["otwory"]["PZ6-C"]
        stare = o["d"]
        try:
            o["d"] = 90
            self.assertTrue([q for q in K.kontrole() if not q[1] and "mieszczą się w otworach" in q[0]])
        finally:
            o["d"] = stare

    def test_wykrywa_zlacza_w_bruzdzie(self):
        """P-323: zejście z prawej strony zostawia złącza kielichowe w tynku."""
        b = K.T["W2"]["bruzda"]
        stare = b["xy"]
        try:
            b["xy"] = [15191, stare[1]]
            self.assertTrue([q for q in K.kontrole() if not q[1] and "z lewej" in q[0]])
        finally:
            b["xy"] = stare

    def test_skropliny_jak_na_arkuszach_poddasza(self):
        """IS-11, IS-2.05 i IS-2.06 biorą trasę z poddasze.yaml; do P-323 została tam stara."""
        self.assertEqual(K.C.Y("poddasze.yaml")["skropliny"]["W17"], K.D["skropliny"]["W17"]["pkt"])

    def test_profil(self):
        """Rury nigdy pod wierzchem stropu ani w kanale, nachylenie najwyżej 1:4, promień łuku co najmniej 3 średnice."""
        r = K.EL[0]["d"] / 2
        for k in K.T:
            p = K.profil(k)
            self.assertGreaterEqual(min(z for _, z in p) - r, 3000)
            self.assertLessEqual(max(abs(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(p, p[1:]) if b[0] - a[0] > 5), .251)
            for a, b, h, n in K.przeszkody(k):
                self.assertGreaterEqual(min(z for s, z in p if a <= s <= b) - r, 3000 + h - .1, (k, n))
        self.assertGreaterEqual(min(K.D["rury"]["luki"].values()), 3 * K.D["rury"]["gaz"])

    def test_obwody_w_bazie_elektryki(self):
        """Aparat, faza i kabel jak w klimatyzacja.yaml; przecinek bez cudzysłowu ucina w YAML przekrój 2,5 do 2."""
        e = K.C.yaml.safe_load((K.C.BAZA / "elektryka_sh.yaml").read_text("utf8"))
        ob = {**e["obwody_zmiany"], **e["obwody_nowe"]}
        for k, v in K.Z.items():
            o = ob[v["obwod"]]
            self.assertIn(k, o["Odbiór"])
            self.assertEqual(o["Kabel"], "YKY 3×2,5")
            self.assertTrue(o["Zabezp."].endswith(f"C{v['zabezpieczenie_A']}"), k)
            self.assertEqual(o.get("Faza", "L1"), v["faza"])


if __name__ == "__main__":
    unittest.main()
