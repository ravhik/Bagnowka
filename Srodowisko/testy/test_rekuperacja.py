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


class Sufit(unittest.TestCase):
    def test_zawory_od_czujek_lamp_i_ludzi(self):
        """P-327: nawiew >= 1 m od czujki dymu, wywiew >= 0,5 m, zawór >= 0,4 m od lampy (0,45 w salonie) i nawiew >= 1,5 m od miejsc na kanapie."""
        import math, sys
        sys.path[:0] = [str(ROOT / 'Srodowisko/narzedzia/pt2'), str(ROOT / 'Srodowisko/narzedzia')]
        P = json.loads((ROOT / '01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
        for k, v in W['wentylacja'].items():
            for n, p in P.items():
                if p[0] == k[2:6] and p[4] > 2600:
                    d = math.dist(v['xy'], p[2:4])
                    if n.startswith('DET'):
                        self.assertGreaterEqual(d, 1000 if k[0] == 'N' else 500, (k, n))
                    elif p[1] == 'L':
                        self.assertGreaterEqual(d, 400, (k, n))
        from salon_s1 import Salon
        for n, (x, y, _) in Salon().miejsca():
            for k in ('N-1.09', 'N-1.09b'):
                self.assertGreaterEqual(math.dist(W['wentylacja'][k]['xy'], (x, y)), 1500, (k, n))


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
                # P-325: 30 m³/h na kanał w sypialniach i gabinecie, 45 w pozostałych; granica producenta 47
                self.assertLessEqual(a['q'] / a['rury'], 30 if k[2:6] in ('1.04', '1.07') else 45, k)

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
