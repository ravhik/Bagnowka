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

    def test_podloga_drewniana(self):
        k = self.k
        # Granica gres | deska w portalu: jedna linia z uskokiem sufitu, pełna szerokość przejścia.
        self.assertEqual(k.floor_cfg['granica_x'], k.cfg['sufit_gk']['strefa_x_mm'][0])
        self.assertAlmostEqual(k.hall_floor.bounds[0], k.floor_cfg['granica_x'], delta=1)
        self.assertGreaterEqual(min(k.board_edges()), 60)
        self.assertAlmostEqual(sum(g.area for _, g in k.boards), k.wood_floor.area, delta=100)
        self.assertEqual(k.wood_floor.geom_type, 'Polygon')
        # Żadna deska nie jest węższa niż 40 mm, szersza niż 180 mm ani dłuższa niż 2000 mm.
        for _, g in k.boards:
            x0, y0, x1, y1 = g.bounds
            self.assertTrue(40 <= y1 - y0 <= 180.1 and 300 <= x1 - x0 <= 2000.1, g.bounds)
        for name, (x0, y0, x1, y1) in k.door_joints.items():
            self.assertTrue(box(*k.building.otwory[name]['rect']).buffer(20).contains(box(x0, y0, x1, y1)), name)
        # Styki czołowe w sąsiednich rzędach korytarza.
        ends = {}
        for row, g in k.boards:
            if g.bounds[3] < -8480 and g.bounds[3] - g.bounds[1] > 100 and g.bounds[1] > -9940 and g.bounds[0] < 13900:
                ends.setdefault(row, set()).add(round(g.bounds[2]))
        for a, b in zip(sorted(ends), sorted(ends)[1:]):
            inner = [[x for x in ends[r] if x < 15440] for r in (a, b)]
            self.assertGreaterEqual(min(abs(x - y) for x in inner[0] for y in inner[1]), 500)

    def test_dylatacja_portalu_bez_rur(self):
        import podlogowka_dom as p
        joint = box(self.k.floor_cfg['granica_x'] - 5, -9884, self.k.floor_cfg['granica_x'] + 5, -8574)
        self.assertFalse([n for n, g in p.rury().items() if g.buffer(8).intersects(joint)])
        self.assertAlmostEqual(p.obliczenia()['CO02.06']['R_lb'], .11)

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
