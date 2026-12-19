"""Regresje funkcji pralni. Uruchom po scal_dom.py --model."""
import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'narzedzia/pt2'))
from pralnia_w3 import Pralnia, DATA, read, scenariusze_w3


class TestPralnia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Pralnia()

    def setUp(self):
        self.p = deepcopy(self.base)

    def test_scalenie(self):
        model = read(DATA/'parter_PT02.yaml')
        self.assertEqual(self.p.f, model['funkcje_pom']['1.03'])
        self.assertEqual(len(scenariusze_w3(model['meble'])), 3)

    def test_scenariusze(self):
        self.assertEqual(self.p.errors(), [])
        self.assertEqual(self.p.measures(), dict(agd=1160, otwarte=715, prasowanie=780,
                                               blat=1330, kosz=880, serwis=1690))
        self.assertEqual(self.p.ironing.bounds[0]-max(v[-1] for v in self.p.machines),335)

    def test_stala_deska_w2(self):
        self.p.rows['R06'][2:6] = [13200,-6220,400,1240]
        self.assertIn('prześwit otwarte', self.p.errors())

    def test_gniazda_w2(self):
        for k,y in [('GN6',-5550),('GN54',-7550),('GN5',-7120)]:
            self.p.points[k][3] = y
        errs=self.p.errors()
        for k in ['GN5','GN6','GN54']:
            self.assertTrue(any(k in s for s in errs))

    def test_kosz_na_blacie(self):
        self.p.f['zsyp']['spod']=900
        self.assertIn('zajęty blat', self.p.errors())

    def test_kolizja_wysuwu(self):
        self.p.f['blat']['wysuw']=760
        self.assertIn('droga sortowanie',self.p.errors())

    def test_odwrocone_drzwi(self):
        self.p.catalog['AGD-SUSZARKA']['zawias']='L'
        self.assertIn('zawias suszarka',self.p.errors())

    def test_szersza_pralka(self):
        self.p.catalog['AGD-PRALKA']['wym']='700×590×845'
        self.assertIn('kolizja korpusów',self.p.errors())

    def test_glebsza_suszarka(self):
        self.p.catalog['AGD-SUSZARKA']['glebokosc_otwarte']=1230
        self.assertIn('prześwit otwarte',self.p.errors())
        self.assertIn('droga otwieranie',self.p.errors())

    def test_przestawiony_zawor(self):
        self.p.water['PR1']['xy']=[11685,-5460]
        self.assertIn('PR1 poza rewizją',self.p.errors())


if __name__ == '__main__':
    unittest.main()
