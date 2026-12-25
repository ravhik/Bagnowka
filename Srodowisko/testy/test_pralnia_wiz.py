"""Kontrola kadrów bramki 2 pralni W6."""
import sys
import tempfile
import unittest
from pathlib import Path

PT = Path(__file__).resolve().parents[1]/'narzedzia/pt2'
sys.path.insert(0, str(PT))
from pralnia_funkcja import Pralnia, ROOM
from pralnia_wiz import kadry, sprawdz_zestaw


class KadryPralni(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = Pralnia()
        cls.cameras = kadry()

    def test_tryby_i_kadry(self):
        modes = [row[5] for row in self.cameras.values()]
        self.assertEqual(sorted(modes), sorted(['wejscie','detal','serwis','prasowanie','agd','przekroj','pralka','suszarka']))
        for name, (_, pos, _, lens, hour, mode, _, _) in self.cameras.items():
            with self.subTest(name=name):
                x,y,z = pos
                self.assertTrue(1250 <= z <= 1550 and 18 <= lens <= 28)
                self.assertTrue(self.p.s < y < self.p.n)
                self.assertIn(hour, ('dzien', 'wieczor'))
                self.assertTrue(x > self.p.e if mode == 'przekroj' else self.p.w < x < self.p.e)

    def test_kadry_serwisowe_stoja_przed_urzadzeniem(self):
        # Kamera nie może znaleźć się w obwiedni wysuniętej pralki ani suszarki.
        for row in self.cameras.values():
            if row[5] in ('pralka','suszarka'):
                body = next(v[1] for v in self.p.pulled if v[0]==row[5])
                self.assertLess(row[1][1], body.bounds[1]-600)

    def test_brak_kadru(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            for name in list(self.cameras)[1:]:
                (path/name).touch()
            with self.assertRaisesRegex(ValueError, 'Niespójny zestaw'):
                sprawdz_zestaw(path)

    def test_tylko_obowiazujace_kadry(self):
        # W pokoju zostają wyłącznie kadry zatwierdzonej W7.
        names = [f.name for f in (ROOM/'02_wnetrze').glob('*.png')]
        self.assertEqual(len(names), 10)
        self.assertTrue(all(n.startswith('W7_') for n in names), names)


if __name__ == '__main__':
    unittest.main()
