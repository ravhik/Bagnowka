"""Regresje G1 • obwiednie, ruch i jednostki punktów rev2."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'narzedzia/pt2'))
from garaz_g1 import DATA, ROOT, check


class TestGaraz(unittest.TestCase):
    def setUp(self):
        self.items=deepcopy(DATA['meble'])
        self.pts=json.loads((ROOT/'01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']

    def test_scenariusze(self):
        for ev in [False,True]:
            values,errors=check(self.items,self.pts,ev)
            self.assertEqual(errors,[])
            self.assertEqual(values['srodek'],920)
            self.assertEqual(values['wozek'],50 if ev else 55)
            self.assertEqual(values['wschod'],975 if ev else 995)

    def test_punkty_rev2_w_milimetrach(self):
        for key in ['GN33','W12','W8','KT13','CAM01']:
            with self.subTest(key=key):
                pts=deepcopy(self.pts)
                pts[key][2]*=1000
                self.assertIn(key+' skala',check(self.items,pts)[1])

    def test_drugi_wallbox_pozostaje_rezerwa(self):
        self.assertEqual(sum(m[1]=='wallbox' for m in self.items.values()),1)
        self.assertEqual(self.items['W9-REZ'][1],'rezerwa_ev')
        self.assertIn('bez aparatu',self.pts['W9'][6])
        self.pts['W9'][3]=-4172
        self.assertIn('W9 poza obudową',check(self.items,self.pts)[1])

    def test_za_gleboki_rower(self):
        self.items['ROWER-4'][2]-=50
        self.items['ROWER-4'][4]+=50
        self.assertIn('ROWER-4 luz',check(self.items,self.pts)[1])

    def test_zakupy_za_autem(self):
        self.items['BESS'][2:4]=[5810,-6545]
        self.assertIn('droga do domu / BESS',check(self.items,self.pts,True)[1])

    def test_warsztat(self):
        self.pts['GN33'][3]=-3050
        self.pts['GN34'][3]=-3190
        self.items['KOSIARKA'][6]=890
        errors=check(self.items,self.pts)[1]
        self.assertIn('GN34 nad blatem',errors)
        self.assertIn('GN33 / drzwi',errors)
        self.assertIn('wnęka / wyjazd kosiarki',errors)


if __name__=='__main__':
    unittest.main()
