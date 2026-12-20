"""Testy geometrii W7. Celowe błędy muszą zostać wykryte."""
import ast
import sys
import unittest
from pathlib import Path

PT2 = Path(__file__).resolve().parents[1]/'narzedzia/pt2'
sys.path.insert(0, str(PT2))
from pralnia_w7 import PralniaW7


class W7(unittest.TestCase):
    def setUp(self):
        self.p = PralniaW7()

    def blad(self, fragment):
        self.assertTrue(any(fragment in e for e in self.p.errors()), self.p.errors())

    def test_bez_bledow(self):
        self.assertEqual(self.p.errors(), [])

    def test_suma_sciany(self):
        p = self.p
        self.assertEqual(640+p.blat_dl+(p.yp-p.y0)+p.strefa[0]+180, p.n-p.s)
        self.assertEqual((p.blat_dl, p.yp-p.y0, p.strefa[0]), (1089, 646, 834))

    def test_uwagi_inwestora(self):
        p = self.p
        self.assertEqual(p.zsyp[1], p.y0)                       # słupek przy samym zsypie
        self.assertFalse([k for k in p.stale if 'serwisowa' in k or 'wieszak' in k])
        self.assertLess(p.co02[1]-p.g['R-TECH'].bounds[3], 20)  # rozdzielacz przy szafie RPral
        kosz = p.kosze
        for b in (p.pr1, p.co02):                               # wszystko za koszami, pod blatem
            self.assertLess(b[3], next(p.kosze)[1][0])
            self.assertLess(b[5], 868)
        self.assertEqual(len(list(kosz)), 4)
        self.assertGreaterEqual(p.deska_zlozona[0], p.window['rect'][2])

    def test_dwanascie_scenariuszy(self):
        q = self.p.scenariusze()
        self.assertEqual([s['nr'] for s in q], list(range(1, 13)))
        self.assertEqual({s['nr']: s['mm'] for s in q}[8], 880)
        self.assertEqual({s['nr']: s['mm'] for s in q}[1], 1222)

    def test_szersza_suszarka(self):
        self.p.c['suszarki']['szerokosc'] = 830
        self.blad('suszarka nie mieści się')

    def test_glebsze_polki_koliduja_z_praniem(self):
        self.p.c['polki_ks1']['glebokosc'] = 260
        self.blad('pranie × półka KS1')

    def test_stacja_w_wysiegu_suszarek(self):
        self.p.c['polki_ks1']['szersza']['x0'] = 12100
        self.blad('w wysięgu suszarek')

    def test_gotowa_podstawa_za_wysoka(self):
        self.p.c['rama']['plyta'][2] = 65                       # tyle podnosi podstawa Meliconi
        self.blad('blenda nie przepuszcza')

    def test_kolo_na_wpuscie(self):
        self.p.c['rama']['rozstaw_kol'][1] = 240
        self.blad('wpuście WP1')

    def test_za_dlugi_wysuw(self):
        self.p.c['rama']['wysuw'] = 700
        self.blad('scenariusz 9')

    def test_deska_za_blisko_prania(self):
        self.p.c['deska']['od_sciany'] = 260
        self.blad('scenariusz 8')

    def test_deska_zaslania_okno(self):
        self.p.c['deska']['przechowanie']['glebokosc'] = 200
        self.blad('deska zasłania okno')

    def test_rewizja_zaslonieta(self):
        self.p.c['suszarki']['poziomy'][0] = 900
        self.blad('rewizja KS1')

    def test_gniazda_nizej_niz_woda(self):
        self.p.c['przylacze']['gniazda_z'] = 450
        self.blad('gniazda pod wodą')

    def test_petla_odplywu(self):
        self.p.c['przylacze']['petla_z'] = 700
        self.blad('pętla odpływu')

    def test_rozdzielacz_na_przylaczu(self):
        self.p.c['blat']['co02_przesuniecie'] = -300
        self.blad('CO02 i PR1')

    def test_za_wysoki_kosz(self):
        self.p.c['blat']['kosz'][2] = 560
        self.blad('luz koszy')

    def test_komplet_kadrow(self):
        """Dziesięć kadrów ze zlecenia, każdy z określonym stanem ruchomych elementów."""
        src = ast.parse((PT2/'render_pralnia_w7.py').read_text('utf8'))
        kadry = next(ast.literal_eval(s.value) for s in src.body if isinstance(s, ast.Assign) and getattr(s.targets[0], 'attr', '') == 'KADRY')
        self.assertEqual(''.join(sorted(kadry)), 'abcdefghij')


if __name__ == '__main__':
    unittest.main()
