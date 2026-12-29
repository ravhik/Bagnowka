"""P-331: sterowanie strefy dziennej zgodne z bazą, modułami i geometrią; celowe błędy muszą zostać wykryte."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'narzedzia/pt2'))
import sterowanie_dzienna as D

S, P, I, A = D.wczytaj()


class Sterowanie(unittest.TestCase):
    def blad(self, regula, f):
        q = [copy.deepcopy(x) for x in (S, P, I, A)]
        f(*q)
        self.assertIn(regula, {e[1] for e in D.kontrola(*q)})

    def test_dane(self):
        self.assertEqual(D.kontrola(S, P, I, A), [])

    def test_dokument_aktualny(self):
        self.assertEqual(D.DOK.read_text(encoding='utf8'), D.dokument(S, P, A))

    def test_mechanizm(self):
        self.blad('SD-01', lambda s, *_: s['punkty']['KL11']['moduly'][0].update(mech='TEW4.01'))

    def test_adres(self):
        self.blad('SD-02', lambda s, p, *_: p['KL25'].__setitem__(5, p['KL25'][5].replace('DI17', 'DI23')))

    def test_raster(self):
        self.blad('SD-03', lambda s, *_: s['punkty']['KL10']['moduly'][2]['poz'].__setitem__(1, -10190))

    def test_zaslona(self):
        """Położenie z rev2 (X 8790) było za zasłoną."""
        self.blad('SD-04', lambda s, *_: s['punkty']['KL11']['moduly'][0].update(poz=[8790, -13185, 1100]))

    def test_pod_panelem(self):
        def f(s, *_):
            for m, y in zip(s['punkty']['KL10']['moduly'], (-10429, -10500, -10571)):
                m['poz'][1] = y
        self.blad('SD-04', f)

    def test_jeden_kabel(self):
        self.blad('SD-05', lambda s, *_: s['punkty']['KL25'].update(kable={'C417': [f'k{i}' for i in range(1, 9)]}))

    def test_blokada(self):
        self.blad('SD-06', lambda s, p, i, a: i['moduly_io'][0].update(assign=i['moduly_io'][0]['assign'].replace('DI21 KT08', 'DI21 —')))


if __name__ == '__main__':
    unittest.main()
