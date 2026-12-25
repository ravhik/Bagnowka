"""Regresje odnotowane przy optymalizacji K1 parteru."""
import sys
import unittest
from pathlib import Path

from shapely.geometry import Point, box

NARZEDZIA = Path(__file__).resolve().parents[1] / 'narzedzia'
sys.path[:0] = [str(NARZEDZIA), str(NARZEDZIA / 'pt2')]
from komunikacja import Komunikacja, width


class TestKomunikacja(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k = Komunikacja()

    def test_drzwi_wc(self):
        empty, swing, folded = self.k.hall_widths()
        self.assertAlmostEqual(empty, 1311, delta=2)
        self.assertLess(swing, self.k.limits['dostep_do_kl24_mm'])
        self.assertGreaterEqual(folded, self.k.limits['korytarz_mm'])
        bedroom = self.k.building.otwory['D-1.07']['rect']
        leaf = self.k.leaf_wc_folded()
        self.assertGreaterEqual(bedroom[0] - leaf.bounds[2], 100)
        self.assertFalse([p for p in self.k.points.values() if p[0] == '1.02' and leaf.buffer(40).contains(Point(p[2:4])) and p[4] < 2100])

    def test_stol_i_dostep_do_klawiszy(self):
        widths = self.k.widths_by_layout
        self.assertLess(widths['baza'][1], self.k.limits['dostep_do_kl24_mm'])
        self.assertGreaterEqual(widths['propozycja'][1], self.k.limits['dostep_do_kl24_mm'])
        self.assertGreaterEqual(widths['propozycja'][0], widths['codzien'][0])
        self.assertEqual(len(self.k.layouts['propozycja'][1]), 10)
        self.assertGreaterEqual(self.k.o5_width(), self.k.limits['droga_z_taca_mm'])

    def test_oddzielne_obszary_nie_tworza_przejscia(self):
        space = box(0, 0, 900, 2000).union(box(910, 0, 1810, 2000))
        self.assertEqual(width(space, Point(450, 1000), Point(1360, 1000)), 0)
