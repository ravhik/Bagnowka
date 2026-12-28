"""P-229 / P-234: lampy natynkowe parteru (tuba Ø ≤ 90, wys. 120) poza zasięgiem drzwi i frontów oraz zaworów wentylacji."""
import json
import math
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Srodowisko/narzedzia/pt2'))
P = json.loads((ROOT / '01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
Z = yaml.safe_load((ROOT / 'Srodowisko/dane/zabudowy.yaml').read_text('utf8'))
W = yaml.safe_load((ROOT / '01_Baza_Domu/instalacje/wentylacja_ac.yaml').read_text('utf8'))
R, SPOD, LUZ = 45, 2800 - 120, 20
POKOJE = ('1.01', '1.06', '1.07', '1.10', '1.11', '1.12')
LAMPY = {k: a[2:4] for k, a in P.items() if a[0] in POKOJE and a[1] == 'L' and a[4] == 2800}


def luz_skrzydla(lampa, zawias, promien):
    """Odstęp obudowy lampy od łuku skrzydła (pełny okrąg, wariant ostrożny)."""
    return math.dist(lampa, zawias) - promien - R


class Lampy(unittest.TestCase):
    def test_opisy(self):
        self.assertEqual(len(LAMPY), 4 + 2 + 4 + 4 + 6 + 1)
        for k in LAMPY:
            self.assertIn('natynkow', P[k][8], k)
            self.assertNotIn('puszka', P[k][8], k)

    def test_wc_sufit_gk(self):
        import wc_dane as D
        self.assertEqual(D.H, 2660)
        for k in ('WC1', 'MW4'):
            self.assertEqual(P[k][4], D.H, k)
            self.assertIn('wpuszczan', P[k][8], k)
        self.assertLess(D.ZAB_WC['z_szafka1'], D.H)
        self.assertLess(D.ZAB_WC['polki_z'][-1] + 250, D.ZAB_WC['z_szafka1'])

    def test_drzwi_loftowe_E06(self):
        self.assertGreaterEqual(luz_skrzydla(LAMPY['K1c'], (11493, -8269), 950), LUZ)
        self.assertLess(luz_skrzydla((10700, -7850), (11493, -8269), 950), 0)           # poprzednie miejsce

    def test_szafa_w_przejsciu(self):
        import syp_dane as D
        fr = [e['b'] for e in D.elementy() if e['id'].startswith('SZP-F')]
        self.assertEqual(len(fr), 6)
        for k in ('SM1a', 'SM1b'):
            x, y = LAMPY[k]
            for b in fr:
                for yz in (b[1], b[4]):
                    self.assertGreaterEqual(luz_skrzydla((x, y), (b[3], yz), b[4] - b[1]), LUZ, k)

    def test_wysokie_fronty_kuchni(self):
        n = 0
        for c in Z['ciagi'].values():
            if c.get('pom') not in ('1.10', '1.11') or c.get('skos'):
                continue
            a = math.radians(c['rot'])
            sw = lambda x, y: (c['pocz'][0] + x * math.cos(a) - y * math.sin(a), c['pocz'][1] + x * math.sin(a) + y * math.cos(a))
            for m in c['moduly']:
                for z0, z1, typ in m.get('fronty', []):
                    if z1 <= SPOD or typ == 'panel':
                        continue
                    y = -(m.get('glab') or c['korpus']['gl']) - 19
                    x0, x1 = m['x'], m['x'] + m['szer']
                    for k, p in LAMPY.items():
                        if typ == 'klapa':
                            dx, dy = p[0] - c['pocz'][0], p[1] - c['pocz'][1]
                            lx, ly = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
                            luz = max(x0 - lx, lx - x1, y - ly - (z1 - z0)) - R
                        else:
                            s = (x1 - x0) / (2 if typ == 'drzwi2' else 1)
                            luz = min(luz_skrzydla(p, sw(x, y), s) for x in (x0, x1))
                        self.assertGreaterEqual(luz, LUZ, f"{k} – {m['id']}")
                        n += 1
        self.assertGreater(n, 40)

    def test_zawory(self):
        for k, p in LAMPY.items():
            for w, a in W['wentylacja'].items():
                if P[k][0] == w[2:]:
                    self.assertGreaterEqual(math.dist(p, a['xy']), 399, f'{k} – {w}')


if __name__ == '__main__':
    unittest.main()
