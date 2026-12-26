"""Regresje G3 • obwiednie, ruch i jednostki punktów rev2."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'narzedzia/pt2'))
from garaz_g3 import DATA, ROOT, check, technical_scenario, G, T, CONFIG, budget, audit_sources


class TestGaraz(unittest.TestCase):
    def setUp(self):
        self.items=deepcopy(DATA['meble'])
        self.pts=json.loads((ROOT/'01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']

    def test_scenariusze(self):
        for ev in [False,True]:
            values,errors=check(self.items,self.pts,ev)
            self.assertEqual(errors,[])
            self.assertEqual(values['srodek'],910)
            self.assertGreater(values['luz'],10)
            self.assertEqual(values['blat'],905 if ev else 980)
            self.assertEqual(values['wschod'],670 if ev else 690)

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

    def test_rower_poza_obrysem(self):
        self.items['ROWER-4'][2]-=50
        self.items['ROWER-4'][4]-=50
        self.assertIn('ROWER-4 obrys',check(self.items,self.pts)[1])

    def test_zakupy_za_autem(self):
        self.items['BESS'][2:4]=[5810,-6000]
        self.assertIn('droga do domu / BESS',check(self.items,self.pts,True)[1])

    def test_warsztat(self):
        self.pts['GN33'][3]=-3050
        self.pts['GN34'][3]=-3190
        self.items['KOSIARKA'][6]=890
        errors=check(self.items,self.pts)[1]
        self.assertIn('GN34 nad blatem',errors)
        self.assertIn('GN33 / drzwi',errors)
        self.assertIn('kosiarka przy DG1',errors)

    def test_wieszak_zamiast_podporki(self):
        self.items['ROWER-3'][6]=1830
        self.assertIn('ROWER-3 obrys',check(self.items,self.pts)[1])

    def test_przeniesienie_rozdzielnic(self):
        self.assertEqual(technical_scenario()[3:6],[1095,1000,'OK'])
        self.pts['UP-RG'][2]=900
        self.assertIn('UP-RG poza RG',technical_scenario(pts=self.pts)[6])
        moving=deepcopy(T['meble'])
        moving['RACK'][3]-=150
        self.assertIn('serwis RACK / SOL',technical_scenario(moving)[6])

    def test_dostep_do_wodomierza(self):
        from unittest.mock import patch
        from shapely.affinity import translate
        from garaz_g3 import technical
        before=technical()
        before['SOL']=translate(before['SOL'],xoff=380)
        with patch('garaz_g3.technical',return_value=before):
            self.assertIn('serwis WODA / SOL',technical_scenario()[6])

    def test_bilans(self):
        audit_sources()
        rows,loads,cables,power=budget()
        self.assertEqual(loads,{'DIN':(384,624),'PP':(42,72),'RACK':(22,32),'SW-A':(20,48),'SW-B':(33,48)})
        self.assertEqual(power,264)
        for key in ['pp','sw_b','poe_W']:
            cfg=deepcopy(CONFIG)
            cfg['rack'][key]=dict(pp=2,sw_b=40,poe_W=310)[key]
            with self.assertRaises(ValueError):
                budget(cfg)
        cfg=deepcopy(CONFIG)
        cfg['dodatki']['DIM34']=9
        with self.assertRaisesRegex(ValueError,'DIN'):
            budget(cfg)
        cfg=deepcopy(CONFIG)
        cfg['rack_u'].append([2,1,'UPS 2'])
        with self.assertRaisesRegex(ValueError,'kolizja U'):
            budget(cfg)

    def test_swiatlo(self):
        self.pts['Gr1a'][4]=2360
        self.pts['Gr4'][3]=-2800
        self.pts['GrW'][2]=4700
        errors=check(self.items,self.pts)[1]
        for name in ['Gr1a kinkiet','Gr4 / brama lub belka','lampa warsztatu']:
            self.assertIn(name,errors)

    def test_przejscie_i_serwis(self):
        self.items['WARSZTAT'][2]=2800
        errors=check(self.items,self.pts)[1]
        self.assertIn('wnęka',errors)
        self.assertIn('W10 przy blacie',errors)

    def test_dluzszy_ev_ogranicza_warsztat(self):
        from unittest.mock import patch
        with patch.dict(G,ev_mm=[2000,4550,1750]):
            values,errors=check(self.items,self.pts,True)
            self.assertEqual(values['blat'],855)
            self.assertIn('blat',errors)

    def test_ruch_i_pv(self):
        self.items['W10-INV'][2]-=90
        self.items['ROWER-2'][3]+=160
        errors=check(self.items,self.pts)[1]
        self.assertIn('PV / BESS',errors)
        self.assertIn('luz rowerów',errors)


if __name__=='__main__':
    unittest.main()
