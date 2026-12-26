"""P-237: jeden bilans powietrza domu. P-236: wpust przy saunie mieści się w izolacji podłogi."""
import json
import unittest
from pathlib import Path

import yaml
from shapely.geometry import LineString

ROOT = Path(__file__).resolve().parents[2]
czyt = lambda p: yaml.safe_load((ROOT / '01_Baza_Domu/instalacje' / p).read_text('utf8'))
W, C, I = czyt('wentylacja_ac.yaml'), czyt('poddasze_co_PD11.yaml'), czyt('poddasze.yaml')
PW = {('N' if a['q'] > 0 and a['pom'] in ('2.02', '2.04', '2.05', '2.06') else 'W', a['pom']): abs(a['q'])
      for a in json.loads((ROOT / '00_Wejscie/Projekt sanitarny/_generator/inst.json').read_text('utf8'))['vent'] if a['pom'].startswith('2')}


class Bilans(unittest.TestCase):
    def test_bilans_domu(self):
        b, z, s = W['bilans_domu'], W['wentylacja'], C['sauna']
        n = sum(a['q'] for k, a in z.items() if k.startswith('N-'))
        w = sum(a['q'] for k, a in z.items() if k.startswith('W-'))
        np = sum(q for (t, _), q in PW.items() if t == 'N')
        self.assertEqual((n, np, s['doplyw'][3]), (b['nawiew']['parter'], b['nawiew']['poddasze'], b['nawiew']['sauna']))
        self.assertEqual((w, s['lazienka'][3], s['wyciag'][3], PW['W', '2.07']),
                         (b['wywiew']['parter'], b['wywiew']['lazienka_2.03'], b['wywiew']['sauna'], b['wywiew']['strych_2.07']))
        self.assertEqual(n + np + s['doplyw'][3], b['nawiew']['razem'])
        self.assertEqual(w + s['lazienka'][3] + s['wyciag'][3] + PW['W', '2.07'], b['wywiew']['razem'])
        self.assertEqual(b['nawiew']['razem'], b['wywiew']['razem'])
        self.assertEqual(w - n, b['schodami_na_parter'])
        self.assertLessEqual(b['nawiew']['razem'], .85 * b['centrala']['wydajnosc'])
        for k, a in z.items():
            if k[:2] in ('N-', 'W-'):
                self.assertLessEqual(a['q'] / a['rury'], 30, k)

    def test_wpust_przy_saunie(self):
        o, os_ = I['odpływy'], C['os_odplywu']
        for k in ('N2', 'WP3'):
            konc = os_[k] - .02 * LineString(o[k]).length
            self.assertLessEqual(os_[k] + 25, -90, k)                      # pod jastrychem z rurami CO
            self.assertGreaterEqual(konc - 25, -230 + 15, k)               # nad płytą
            self.assertLessEqual(LineString(o[k]).length, 4000, k)         # bez napowietrzenia, PN-EN 12056-2
        self.assertAlmostEqual(os_['N2'] - .02 * LineString(o['N2']).length, os_['WP3'] - .02 * LineString(o['WP3']).length, delta=1)


if __name__ == '__main__':
    unittest.main()
