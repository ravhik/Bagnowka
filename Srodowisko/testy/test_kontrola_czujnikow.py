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

    def test_ramka_wlacznika(self):
        """P-281 + P-334: H 1100 (lub H 1315 przy KL10 obok HA1) tylko w polu ramki klawiszy; odsunięty czujnik jest błędem."""
        for k in ('TS03', 'TS04', 'TS07', 'TS08', 'TS09'):
            self.assertEqual(P[k][4], 1315 if k == 'TS09' else 1100)
            z = list(P[k])
            os_ = 3 if k in ('TS08', 'TS09') else 2
            z[os_] -= 40
            self.assertIn((k, 'CT-02'), {w[:2] for w in KC.sprawdz({**P, k: z})}, k)

    def test_bez_osobnego_pola(self):
        """P-333, P-334: czujnik obok klawisza zamiast pod nim jest błędem."""
        z = list(P['TS09'])
        z[4] = 1315
        z[3] -= 71
        self.assertIn(('TS09', 'CT-06'), {w[:2] for w in KC.sprawdz({**P, 'TS09': z})})

    def test_poddasze(self):
        """P-238: TS13 stał w szczelinie między sauną a drzwiami."""
        import yaml
        self.assertEqual(KC.sprawdz_poddasze(), [])
        y = yaml.safe_load(next((S.parent / '02_Kondygnacje/02_Poddasze').glob('2.03*/pokoj.yaml')).read_text(encoding='utf8'))
        y['punkty']['TS13']['xyz'] = [10010, -8304, 1500]
        self.assertTrue(any('A01' in w[2] for w in KC.sprawdz_poddasze({'2.03': y})))

    def test_panele(self):
        self.assertEqual(P['HA1'][2:5], [11525, -10380, 1350])
        self.assertFalse({'PN2', 'PN3', 'HA1-R', 'TS10'} & set(P))
        self.assertEqual(json.loads((S / 'dane/punkty_parter_baza.json').read_text(encoding='utf8'))['punkty']['HA1'], P['HA1'])

    def test_kuchnia_klawisze(self):
        """P-331 zastępuje P-231: moduł światła i moduł osłon, nie więcej niż 8 klawiszy."""
        for a in ('k1→IO1.DI05', 'k1→PWM1.IN3', 'k2→PWM1.IN5', 'k5→IO1.DI14', 'k8→IO1.DI17'):
            self.assertIn(a, P['KL25'][5])
        self.assertNotIn('k9', P['KL25'][5])

    def test_czytnik_i_zamek_drzwi_wejsciowych(self):
        """P-233: czytnik w murze po stronie klamki, poza łukiem skrzydła; zamek przy krawędzi skrzydła."""
        import yaml
        d = yaml.safe_load((S.parent / '01_Baza_Domu/budynek.yaml').read_text(encoding='utf8'))['otwory']['Dz1']
        zx, zy = d['skrzydlo']['zawias']
        szer = d['skrzydlo']['szer']
        def dobry(x, y):
            return ((x - zx) ** 2 + (y - zy) ** 2) ** .5 > szer + 300 and not d['rect'][0] - 100 < x < d['rect'][2] + 100
        self.assertTrue(dobry(*P['KD01'][2:4]))
        self.assertFalse(dobry(11200, -4580))                      # położenie z rev2, zasłonięte otwartymi drzwiami
        self.assertLess(abs(P['KD02'][2] - (zx - szer)), 80)
        self.assertGreater(abs(9300 - (zx - szer)), 80)            # położenie z rev2, przy doświetlu


if __name__ == '__main__':
    unittest.main()
