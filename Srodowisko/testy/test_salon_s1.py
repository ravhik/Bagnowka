"""Testy koncepcji salonu 1.09 S1, etap 2. Celowe błędy muszą zostać wykryte."""
import sys
import unittest
from pathlib import Path

PT2 = Path(__file__).resolve().parents[1]/'narzedzia/pt2'
sys.path.insert(0, str(PT2))
from salon_s1 import Salon


class S1(unittest.TestCase):
    def setUp(self):
        self.s = Salon()

    def blad(self, fragment):
        e = self.s.errors()
        self.assertTrue(any(fragment in x for x in e), e)

    def test_bez_bledow(self):
        self.assertEqual(self.s.errors(), [])

    def test_ustalenia_inwestora(self):
        c = self.s.c
        self.assertEqual(c['ustalenia']['tv_max'], 100)
        self.assertEqual(c['ustalenia']['osoby'], 5)
        self.assertEqual(len(self.s.miejsca()), 5)                       # trzy na sofie, otomana, fotelik
        self.assertIn('zasłony', c['ustalenia']['zaslony'])
        self.assertEqual(len(c['sofy']), 3)
        self.assertTrue(all(m['modulowa'] for m in c['sofy']))

    def test_film_100(self):
        f = {r['miejsce']: r for r in self.s.film()}
        self.assertTrue(30 <= f['sofa 2']['fov'] <= 40)
        self.assertLess(max(r['kat'] for r in f.values()), 35)
        d = 100*25.4
        self.assertTrue(1.2*d <= f['sofa 2']['odl'] <= 1.9*d)

    def test_przejscia(self):
        sc = {q['nazwa']: q['mm'] for q in self.s.scenariusze()}
        self.assertGreaterEqual(sc['jadalnia – drzwi tarasowe'], 900)
        self.assertGreaterEqual(sc['jadalnia – miejsce 1 na sofie'], 600)
        self.assertTrue(350 <= sc['sofa – stolik'] <= 460)

    def test_fotelik_w_przejsciu(self):
        self.s.c['fotelik']['xy'] = [11250, -13990]                      # pierwsze, odrzucone położenie
        self.blad('jadalnia – miejsce 1 na sofie')

    def test_fotelik_z_saga_przy_sofii(self):
        self.s.c['fotelik']['xy'] = [10200, -13300]                      # miejsce z wariantu Saga — Sofia jest dłuższa o 230
        self.blad('sofa × fotelik')

    def test_fotelik_pod_kominkiem(self):
        self.s.c['fotelik']['xy'] = [10900, -13400]
        self.blad('szyba kominka')

    def test_tv_za_szeroki(self):
        self.s.c['tv']['wym'] = [2500, 1430, 90]
        self.blad('panel węższy')

    def test_tv_za_nisko(self):
        self.s.c['tv']['spod'] = 480
        self.blad('TV za nisko')

    def test_fikus_w_zaslonie(self):
        self.s.c['fikus']['xy'] = [13105, -17000]
        self.blad('zasłona zahacza o fikus')

    def test_mebel_przed_szyba(self):
        self.s.c['pufa']['xy'] = [11900, -13000]
        self.blad('w strefie kominka')

    def test_dywan_pod_skrzydlem(self):
        self.s.c['dywan']['x'] = [10075, 12075]                          # dywan z pierwszej wersji wchodził w pole skrzydła RU
        self.blad('dywan w polu otwierania')

    def test_choinki(self):
        ch = self.s.choinki()
        self.assertFalse(ch['A']['kolizje'] or ch['B']['kolizje'])
        self.assertGreaterEqual(min(ch['A']['drzwi'], 90), 90)              # drzwi tarasowe otwierają się przy choince A
        self.assertLess(ch['A']['drogi']['jadalnia – koniec szezlonga'], 600)   # koniec otomany zajęty — opisane na arkuszu
        self.assertLess(ch['B']['od_krzesel'], 150)                       # krzesło przy rozłożonym stole blisko choinki B

    def test_sofy(self):
        m = {q['kod']: q for q in self.s.dopasowanie_sof()}
        self.assertEqual(self.s.c['sofa']['model'], 'SOFIA')               # wybór inwestora 2026-12-21
        self.assertEqual(m['SOFIA']['wybrana'], '2026-12-21')
        self.assertFalse(m['SOFIA']['kolizje'] or m['SAGA']['kolizje'])
        self.assertEqual(m['WOLKE']['drogi']['jadalnia – miejsce 1 na sofie'], 0)   # Wolke odcina fotelikiem dojście do sofy
        self.assertFalse(m['SOFIA']['robot'] or m['SOFIA']['zaglowki'])   # konsekwencje wyboru opisane w raporcie
        self.assertEqual(len(self.s.c['sofa']['miejsca']), 4)

    def test_wymiar_sciany(self):
        s = self.s
        self.assertEqual(s.e-(s.arch['sciany']['SZ5']['rdzen'][0][2]+15), 4170)
        self.assertEqual(round(s.n-s.s), 4725)


class Koordynacja(unittest.TestCase):
    def setUp(self):
        from salon_kontrola import baza
        self.s = Salon()
        self.d = baza()

    def sprawdz(self, fragment=None):
        from salon_kontrola import kontrola
        e = kontrola(self.s, self.d)
        if fragment:
            self.assertTrue(any(fragment in t for t in e), e)
        else:
            self.assertEqual(e, [])

    def test_salon(self):
        self.sprawdz()
        from salon_kontrola import optyka
        odbicia = optyka(self.s, self.s.punkty())
        self.assertEqual(len(odbicia),20)
        self.assertGreater(min(w[-1] for w in odbicia),1816)

    def test_narozniki(self):
        p = self.d['punkty']
        p['PIR03'][2:4] = [9275,-13670]
        p['KL24'][2:4] = [13445,-13100]
        self.sprawdz('PIR03 poza')
        p['PIR03'][2:4] = [13445,-17000]                  # P-288, odrzucone: przy oknie zamiast przy kominku
        self.sprawdz('PIR03 poza')
        self.sprawdz('KL24 poza')

    def test_dostep_klawiszy(self):
        self.s.c['fotelik']['xy'] = [9760,-13000]
        self.sprawdz('KL24 niedostępne')

    def test_swiateczne_drzewko(self):
        from shapely.geometry import Point
        punkt = Point(9545,-12980).buffer(300)
        self.assertTrue(self.s.choinka('A').disjoint(punkt))
        self.assertTrue(self.s.choinka('B').intersects(punkt))

    def test_odblask_i_olśnienie(self):
        self.s.c['oswietlenie']['cofniecie'] = 5
        self.sprawdz('widoczne źródło')
        self.d['punkty']['S1a'][4] = 1800
        self.sprawdz('odbicie')

    def test_swiatlo(self):
        p = self.d['punkty']
        self.s.c['oswietlenie']['odbicie'] = 0
        self.sprawdz('nierównomiernie')
        p['S1c'][3] = -13760
        self.sprawdz('poza linią')
        p['GN59'][4] = 900
        self.sprawdz('GN59')
        p['S1c'][5] = 'DIM2.O2 (S2)'
        self.sprawdz('błędny kanał')
        self.s.c['oswietlenie']['sceny']['Film'][1] = .2
        self.sprawdz('Film')

    def test_kolizje(self):
        p = self.d['punkty']
        p['HD02'][3] = -15370
        p['DET06'][2:4] = [11600,-13690]
        self.sprawdz('GN15')
        self.sprawdz('DET06')

    def test_rury(self):
        from cad_salon_inst import zasady, petle, osie
        from shapely.geometry import LineString
        self.assertEqual(zasady(),[])
        for q in petle().values():
            self.assertLess(LineString(osie(q)).length,75000)

    def test_stolarka(self):
        r = self.s.c['rtv']
        self.assertGreaterEqual(r['spod'],self.s.c['robot']['przeswit'])
        self.assertEqual(r['h']-r['spod']-2*r['plyta'],294)
        self.assertGreater(r['gl']-r['front']-r['tyl'],339)
        self.assertEqual(r['pod_blatem'],4)


if __name__ == '__main__':
    unittest.main()
