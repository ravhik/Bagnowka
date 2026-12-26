# -*- coding: utf-8 -*-
"""P-231: miejsca czujników temperatury i panelu. Dane projektu bez zmian; stare położenia reguła CT musi wykryć."""
import json
import os
import sys
import unittest
from pathlib import Path

S = Path(__file__).resolve().parents[1]
os.environ.setdefault('BAG_PILOT', 'Srodowisko/_build/parter')
sys.path[:0] = [str(S / 'narzedzia'), str(S / 'narzedzia/pt2')]
import kontrola_czujnikow as KC  # noqa: E402

P = json.loads(KC.BAZA.read_text(encoding='utf8'))['punkty']
STARE = {'TS01': (11380, -4915), 'TS06': (15465, -11510), 'TS08': (13445, -13590), 'TS17': (7600, -4950)}


class Czujniki(unittest.TestCase):
    def test_baza_bez_naruszen(self):
        self.assertEqual(KC.sprawdz(P), [])

    def test_stare_miejsca_wykryte(self):
        for k, (x, y) in STARE.items():
            z = list(P[k])
            z[2:4] = x, y
            self.assertIn(k, {w[0] for w in KC.sprawdz({**P, k: z})}, k)
        z = list(P['TS01'])
        z[3] = -7412                                  # za otwartymi drzwiami E06
        self.assertTrue(KC.sprawdz({**P, 'TS01': z}))
        z = list(P['TS09'])
        z[3] = -10300
        self.assertIn('TS09', {w[0] for w in KC.sprawdz({**P, 'TS09': z})})

    def test_panele(self):
        self.assertEqual(P['HA1'][2:5], [11525, -10500, 1450])
        self.assertFalse({'PN2', 'PN3', 'HA1-R', 'TS10'} & set(P))
        self.assertEqual(json.loads((S / 'dane/punkty_parter_baza.json').read_text(encoding='utf8'))['punkty']['HA1'], P['HA1'])

    def test_kuchnia_cztery_klawisze(self):
        for a in ('k1→IO1.DI05', 'k1→PWM1.IN3', 'k2→PWM1.IN5', 'k3→IO2.DI11', 'k4→IO1.DI14'):
            self.assertIn(a, P['KL25'][5])
        self.assertNotIn('k5', P['KL25'][5])


if __name__ == '__main__':
    unittest.main()
