"""Testy koncepcji salonu 1.09 S1, etap 1. Celowe błędy muszą zostać wykryte."""
import sys
import unittest
from pathlib import Path

PT2 = Path(__file__).resolve().parents[1]/'narzedzia/pt2'
sys.path.insert(0, str(PT2))
from salon_s1 import Salon


class S1(unittest.TestCase):
    def setUp(self):
        self.s = Salon()

    def blad(self, fragment):
        e = self.s.errors()
        self.assertTrue(any(fragment in x for x in e), e)

    def test_bez_bledow(self):
        self.assertEqual(self.s.errors(), [])

    def test_ustalenia_inwestora(self):
        c = self.s.c
        self.assertEqual(c['ustalenia']['tv_max'], 100)
        self.assertEqual(c['ustalenia']['osoby'], 5)
        self.assertEqual(len(self.s.miejsca()), 5)                       # trzy na sofie, otomana, fotelik
        self.assertIn('zasłony', c['ustalenia']['zaslony'])
        self.assertEqual(len(c['sofy']), 3)
        self.assertTrue(all(m['modulowa'] for m in c['sofy']))

    def test_film_100(self):
        f = {r['miejsce']: r for r in self.s.film()}
        self.assertTrue(30 <= f['sofa 2']['fov'] <= 40)
        self.assertLess(max(r['kat'] for r in f.values()), 35)
        d = 100*25.4
        self.assertTrue(1.2*d <= f['sofa 2']['odl'] <= 1.9*d)

    def test_przejscia(self):
        sc = {q['nazwa']: q['mm'] for q in self.s.scenariusze()}
        self.assertGreaterEqual(sc['jadalnia – drzwi tarasowe'], 900)
        self.assertGreaterEqual(sc['jadalnia – miejsce 1 na sofie'], 600)
        self.assertTrue(350 <= sc['sofa – stolik'] <= 460)

    def test_fotelik_w_przejsciu(self):
        self.s.c['fotelik']['xy'] = [11250, -13990]                      # pierwsze, odrzucone położenie
        self.blad('jadalnia – miejsce 1 na sofie')

    def test_tv_za_szeroki(self):
        self.s.c['tv']['wym'] = [2500, 1430, 90]
        self.blad('panel węższy')

    def test_tv_za_nisko(self):
        self.s.c['tv']['spod'] = 480
        self.blad('TV za nisko')

    def test_fikus_w_zaslonie(self):
        self.s.c['fikus']['xy'] = [13105, -17000]
        self.blad('zasłona zahacza o fikus')

    def test_mebel_przed_szyba(self):
        self.s.c['pufa']['xy'] = [11900, -13000]
        self.blad('w strefie kominka')

    def test_dywan_pod_skrzydlem(self):
        self.s.c['dywan']['x'] = [10075, 12075]                          # dywan z pierwszej wersji wchodził w pole skrzydła RU
        self.blad('dywan w polu otwierania')

    def test_choinki(self):
        ch = self.s.choinki()
        self.assertFalse(ch['A']['kolizje'] or ch['B']['kolizje'])
        self.assertGreaterEqual(min(ch['A']['drzwi'], 90), 90)              # drzwi tarasowe otwierają się przy choince A
        self.assertLess(ch['A']['drogi']['jadalnia – koniec szezlonga'], 600)   # koniec otomany zajęty — opisane na arkuszu
        self.assertLess(ch['B']['od_krzesel'], 150)                       # krzesło przy rozłożonym stole blisko choinki B

    def test_sofy(self):
        m = {q['kod']: q for q in self.s.dopasowanie_sof()}
        self.assertFalse(m['SAGA']['kolizje'])
        self.assertTrue(m['WOLKE']['kolizje'])                            # 343 cm nie mieści fotelika przy końcu sofy
        self.assertTrue(m['SAGA']['robot'] and m['SAGA']['zaglowki'])

    def test_wymiar_sciany(self):
        s = self.s
        self.assertEqual(s.e-(s.arch['sciany']['SZ5']['rdzen'][0][2]+15), 4170)
        self.assertEqual(round(s.n-s.s), 4725)


if __name__ == '__main__':
    unittest.main()
