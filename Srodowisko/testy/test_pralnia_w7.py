"""Testy geometrii W7 (etap 1). Celowe błędy muszą zostać wykryte."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'narzedzia/pt2'))
from pralnia_w7 import PralniaW7


class W7(unittest.TestCase):
    def setUp(self):
        self.p = PralniaW7()

    def blad(self, fragment):
        self.assertTrue(any(fragment in e for e in self.p.errors()), self.p.errors())

    def test_warianty_bez_bledow(self):
        for k in 'ABC':
            self.assertEqual(PralniaW7(k).errors(), [], k)

    def test_suma_sciany(self):
        p = self.p
        self.assertEqual(640+(p.y0-p.g['R02'].bounds[1])+(p.yp-p.y0)+p.strefa[0]+180, p.n-p.s)
        self.assertEqual(p.strefa, (632, 812))

    def test_elementy_w6_bez_zmian(self):
        p = self.p
        self.assertEqual(list(p.co02), list(p.equipment['CO02']['box']))
        self.assertEqual([n for n, *_ in p.kosze], ['Sportowe', 'Białe', 'Czarne', 'Kolorowe'])
        self.assertEqual(p.v['kosz'], 300)

    def test_dwanascie_scenariuszy(self):
        q = self.p.scenariusze()
        self.assertEqual([s['nr'] for s in q], list(range(1, 13)))
        self.assertTrue(all(s['ok'] for s in q))
        self.assertEqual({s['nr']: s['mm'] for s in q}[8], 880)

    def test_szersza_suszarka(self):
        self.p.c['suszarki']['szerokosc_max'] = 640
        self.blad('suszarka nie mieści się')

    def test_glebsze_polki_koliduja_z_praniem(self):
        self.p.c['polki_ks1']['glebokosc'] = 260
        self.blad('pranie × półka KS1')

    def test_stacja_w_wysiegu_suszarek(self):
        self.p.c['polki_ks1']['szersza']['x0'] = 12100
        self.blad('w wysięgu suszarek')

    def test_wysoki_podest(self):
        self.p.c['rama']['plyta'][2] = 65      # tyle podnosi gotowa podstawa Meliconi
        self.blad('blenda nie przepuszcza')

    def test_kolo_na_wpuscie(self):
        self.p.c['rama']['rozstaw_kol'][1] = 190
        self.blad('wpuście WP1')

    def test_za_dlugi_wysuw(self):
        self.p.c['rama']['wysuw'] = 700
        self.blad('scenariusz 9')

    def test_deska_za_blisko_prania(self):
        self.p.c['deska']['od_sciany'] = 260
        self.blad('scenariusz 8')

    def test_rewizja_zaslonieta(self):
        self.p.c['suszarki']['poziomy'][0] = 900
        self.blad('rewizja KS1')

    def test_syfon_ponad_karta_bosch(self):
        self.p.c['serwis']['odplyw_max'] = 900
        self.blad('syfon')


if __name__ == '__main__':
    unittest.main()
