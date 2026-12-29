"""Rzut otworów OT-1…3, wzmocnienia WZ-1 i decyzje P-215…P-217."""
import json
import sys
import unittest
from pathlib import Path

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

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

    def test_konstrukcja(self):
        """P-272…P-276: rury nad ławami i poza wieńcem, trzpieniami i schodami; nośność siłowni; selektywność RPral."""
        import kontrola_konstrukcji as KK
        self.assertEqual(KK.bledy(), [])
        self.assertEqual({q[0] for q in KK.strop() if q[5] or q[6]}, {"S1", "S3", "S7"})

    def test_wywiewka(self):
        """P-317: stary wylot KS1 (y −4450, +6,90) stał 2 m nad połacią i musi zostać wykryty."""
        import kontrola_konstrukcji as KK
        v = O.INS["piony"]["KS1"]["wywiewka"]
        dobre, v["pkt"] = v["pkt"], [*v["pkt"][:3], [11900, -4450, 6900]]
        try:
            self.assertTrue([q for q in KK.bledy() if "wylot nad połacią" in q])
        finally:
            v["pkt"] = dobre

    def test_krokwie_wg_k4(self):
        """P-318: krokiew przesunięta o 8 cm względem K-4 musi zostać wykryta, a klapa i kanały omijają jętki."""
        import kontrola_konstrukcji as KK
        import technika_t2 as T2
        self.assertEqual(KK.krokwie_k4(), [])
        k = T2.BUD["dach"]["krokwie"]["K-1"]["x"]
        k[1] -= 86
        try:
            self.assertTrue([q for q in T2.kontrole() if not q[4]])
        finally:
            k[1] += 86

    def test_komplet_zaworow(self):
        we = C.Y("wentylacja_ac.yaml")["wentylacja"]
        opisy = " ".join(q[1] for q in O.otwory())
        self.assertEqual([k for k in we if k not in opisy], [])

    def test_okap_bez_otworow(self):
        """P-324: okap jest pochłaniaczem; S2 i M4 skreślone, numery pozostałych otworów bez zmian."""
        q = {q[0]: q[1] for q in O.otwory()}
        self.assertFalse({"S2", "M4"} & set(q))
        self.assertFalse([k for k, v in q.items() if "okap" in v])
        self.assertIn("kable", q["S21"])
        self.assertEqual(len(q), len(O.otwory()))

    def test_wzmocnienia(self):
        self.assertEqual(W.kontrola(), [])

    def test_kl2_ts02_poza_drzwiami(self):
        r = C.otwory(0)["D-1.07"]["rect"]
        for k in ("PR2", "TS02"):
            self.assertFalse(r[0] - 60 < P[k][2] < r[2] + 60, k)

    def test_hol_oswietlenie_osobno_od_gniazd(self):
        """P-227: oświetlenie z własną ochroną, gniazda poza wiązką w stropie i przy ścianie."""
        obw = C.rev2()[1]
        for q in ("RPral-Q01", "RPral-Q02", "RPral-Q03"):
            self.assertIn("własna", obw[q]["RCD / grupa"], q)
        mur = unary_union([g for _, g in C.sciany(0)])
        for k in ("GN2", "GN60"):
            self.assertLess(mur.distance(Point(P[k][2:4])), 40, k)
            self.assertLess(min(LineString(q).distance(Point(P[k][2:4])) for q in C.DOL["1.02"]), 5, k)
        self.assertGreater(Point(P["GN60"][2:4]).distance(Point(P["KN-P2"][2:4])), 200)

    def test_sterowanie_holu(self):
        """P-230: jeden klawisz, dwa czujniki, dwie puszki rezerwowe; każde drzwi holu widzi czujnik; konfiguracja zgodna z bazą."""
        import hol_esphome as H
        hol = [k for k, v in P.items() if v[0] == "1.02"]
        self.assertEqual([k for k in hol if k.startswith("KL")], ["KL27"])
        self.assertEqual({k for k in hol if k.startswith("PR")}, {"PR2", "PR28"})
        self.assertFalse(H.zgodnosc(H.konfiguracja()))
        pole = C.dom("1.02").pomieszczenia()["1.02"].buffer(5)
        for nazwa, p in (("gabinet", (14480, -7700)), ("sypialnia", (14820, -9800)), ("łazienka", (15400, -8790)), ("pralnia", (13080, -8650)), ("WC", (12900, -9800))):
            self.assertTrue(any(pole.covers(LineString([P[m][2:4], p])) for m in ("MW2", "PIR02")), nazwa)

    def test_lampy_holu(self):
        """P-228 / P-232: lampy >= 0,45 m od ścian i >= 0,5 m od podciągu, żaden punkt sufitu GK pod podciągiem; łączniki w standardzie 120–180 mm od drzwi/narożnika."""
        hol, belka = C.dom("1.02").pomieszczenia()["1.02"], O.belki()["Poz-0.2"]
        for k in ("K4b", "K4c", "K4d"):
            self.assertGreaterEqual(hol.exterior.distance(Point(P[k][2:4])), 450, k)
            self.assertGreaterEqual(belka.distance(Point(P[k][2:4])), 500, k)
        for k, v in P.items():
            if v[0] == "1.02" and v[4] >= 2650:
                self.assertGreater(belka.distance(Point(v[2:4])), 100, k)
        # Standardowa odległość łączników od krawędzi otworu drzwiowego / narożnika wejścia (120–180 mm)
        self.assertTrue(120 <= P["KL27"][2] - 11525 <= 180, "KL27 od narożnika wejścia")
        self.assertTrue(120 <= P["PR28"][2] - 14940 <= 180, "PR28 od ościeża D-1.04")
        self.assertTrue(120 <= 14360 - P["PR2"][2] <= 180, "PR2 od ościeża D-1.07")

    def test_wyjscie_kabli_rpral(self):
        """Otwory nad RPral poza natryskiem 2.03; wiązki z RPral przecinają ściany nośne poddasza tylko w progach."""
        import yaml
        m = yaml.safe_load(next((R / "02_Kondygnacje/02_Poddasze").glob("2.03*/pokoj.yaml")).read_text("utf8"))["meble"]["N2"]
        natrysk = box(m[1], m[2], m[1] + m[3], m[2] + m[4])
        for q in C.OTWORY_RPRAL.values():
            self.assertGreater(box(*q).distance(natrysk), 30)
        drzwi = unary_union([box(*v["rect"]) for v in C.otwory(1).values()])
        nosne = unary_union([g for s, g in C.sciany(1) if s["klasa"] == "nosna"]).difference(drzwi)
        for k, (w, d) in C.WIAZKI.items():
            if "RPral" in d:
                for g in (LineString(w), LineString(w).offset_curve(120)):
                    self.assertFalse(g.intersects(nosne), k)

    def test_lampki_ze_sceny(self):
        self.assertEqual([P["GN84"][5], P["GN85"][5]], ["IO1.DO26", "IO1.DO27"])


if __name__ == "__main__":
    unittest.main()
