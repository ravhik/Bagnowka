"""Regresje funkcji pralni. Uruchom po scal_dom.py --model."""
import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'narzedzia/pt2'))
from pralnia_funkcja import Pralnia, DATA, ROOM, read, scenariusze_pralni


class TestPralnia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Pralnia()

    def setUp(self):
        self.p = deepcopy(self.base)

    def test_scalenie(self):
        """W6 jest tylko migawką porównawczą Srodowisko/dane/pralnia_W6.yaml; model domu ma układ W7 z pokoj.yaml (akceptacja 2026-12-21)."""
        model = read(DATA/'parter_PT02.yaml')
        room = read(ROOM/'pokoj.yaml')
        self.assertEqual(room['funkcja_pralni'], model['funkcje_pom']['1.03'])
        self.assertNotEqual(self.p.f, model['funkcje_pom']['1.03'])
        self.assertEqual(len(scenariusze_pralni(model['meble'])), 3)

    def test_scenariusze(self):
        self.assertEqual(self.p.errors(), [])
        self.assertEqual(self.p.measures(), dict(agd=1160, otwarte=715, prasowanie=780,
                                               blat=1370, kosz=935, serwis=1370, wysuw=509, tyl=130))
        self.assertEqual(self.p.ironing.bounds[0]-max(v[-1] for v in self.p.machines),335)

    def test_blat_od_szafki(self):
        self.p.rows['R-TECH'][4]=280
        self.assertIn('przerwany blat',self.p.errors())

    def test_pion(self):
        self.p.rows['R00'][3] += 10
        self.assertIn('kolizja z KS1',self.p.errors())

    def test_ochrona_boczna(self):
        self.p.f['suszenie']['y'][0] -= 95
        self.assertIn('separacja suszarki i RPral',self.p.errors())

    def test_co_nie_wchodzi_w_blat(self):
        self.p.equipment['CO02']['box'][5]=900
        self.assertIn('CO02 poza rewizją',self.p.errors())

    def test_rezerwa_i_grupy(self):
        rows,n,free=self.p.din
        self.assertEqual((sum(rows),n),(119,182))
        self.assertGreater(free,30)
        self.p.f['technika']['grupy_din']['IO2']+=10
        self.assertIn('pojemność DIN',self.p.errors())
        self.p.f['technika']['rzedy'][0].pop()
        self.assertIn('brak grupy DIN lub duplikat',self.p.errors())

    def test_stala_deska_w2(self):
        self.p.rows['R06'][2:6] = [13200,-6220,400,1240]
        self.assertIn('prześwit otwarte', self.p.errors())

    def test_gniazda_w2(self):
        for k,y in [('GN6',-5550),('GN54',-7550),('GN5',-7120)]:
            self.p.points[k][3] = y
        errs=self.p.errors()
        for k in ['GN5','GN6','GN54']:
            self.assertTrue(any(k in s for s in errs))

    def test_kosz_na_blacie(self):
        self.p.f['zsyp']['spod']=900
        self.assertIn('zajęty blat', self.p.errors())

    def test_wyjecie_kosza(self):
        self.p.f['blat']['wyjecie']=760
        self.assertIn('droga sortowanie',self.p.errors())

    def test_luz_pelnych_koszy(self):
        self.p.catalog['KOSZ-PRALNIA']['wym']='310×400×500'
        self.assertIn('luz kosza 4',self.p.errors())

    def test_dostep_od_gory(self):
        self.p.catalog['KOSZ-PRALNIA']['wym']='300×400×600'
        self.assertIn('luz kosza 1',self.p.errors())

    def test_wystajacy_rozdzielacz(self):
        self.p.equipment['CO02']['box'][3]+=60
        self.assertIn('luz kosza 2',self.p.errors())

    def test_rewizja_po_odstawieniu_trzech(self):
        self.p.equipment['CO02']['box'][1]-=80
        self.assertIn('dostęp do CO02',self.p.errors())

    def test_listwa_ma_isc_za_rozdzielaczem(self):
        self.p.points['LS02'][2:4]=[12200,-7830]
        self.assertIn('LS02 poza CO02',self.p.errors())

    def test_strefa_gospodarcza(self):
        self.p.f['technika']['szafka']['wieniec']=1100
        self.assertIn('RPral poza szafką',self.p.errors())

    def test_drzwiczki_i_wejscie(self):
        self.p.f['technika']['szafka']['glebokosc']=750
        self.assertIn('front w ruchu wejścia',self.p.errors())

    def test_rewizja_ks1(self):
        self.p.rows['R08'][4]-=50
        self.assertIn('brak miejsca na rewizję KS1',self.p.errors())

    def test_odwrocone_drzwi(self):
        self.p.catalog['AGD-SUSZARKA']['zawias']='L'
        self.assertIn('zawias suszarka',self.p.errors())

    def test_szersza_pralka(self):
        self.p.catalog['AGD-PRALKA']['wym']='700×590×845'
        self.assertIn('kolizja korpusów',self.p.errors())

    def test_glebsza_suszarka(self):
        self.p.catalog['AGD-SUSZARKA']['glebokosc_otwarte']=1230
        self.assertIn('prześwit otwarte',self.p.errors())
        self.assertIn('droga otwieranie',self.p.errors())

    def test_przestawiony_zawor(self):
        self.p.water['PR1']['xy']=[11685,-5460]
        self.assertIn('PR1 poza rewizją',self.p.errors())

    # W6, uwagi inwestora z 2026-12-20
    def test_szafa_i_blat_600(self):
        self.assertEqual((self.p.rows['R-TECH'][4],self.p.rows['R02'][4],
                          self.p.f['technika']['szafka']['glebokosc']),(600,600,600))

    def test_ten_sam_blat_nad_agd(self):
        self.assertEqual(self.p.f['agd']['blat']['gr'],self.p.f['blat']['gr'])
        self.p.f['agd']['blat']['gora']=1330
        self.assertIn('blat za nisko nad AGD',self.p.errors())

    def test_polka_nad_blatem(self):
        self.p.f['agd']['polki'][0]=1600
        errs=self.p.errors()
        self.assertIn('półka za nisko nad blatem AGD',errs)
        self.assertIn('linia półek',errs)

    def test_suszarka_pod_szafka(self):
        y,cab=self.p.f['suszenie']['y'],self.p.f['wiszaca']['y']
        self.assertTrue(cab[0]<=y[0]<y[1]<=cab[1])
        self.p.f['suszenie']['z']=1480
        self.assertIn('szafka wisząca',self.p.errors())

    def test_szafka_nie_wchodzi_w_zsyp(self):
        self.p.f['wiszaca']['y'][1]=-6950
        self.assertIn('suszarka poza szafką wiszącą',self.p.errors())

    def test_dostep_za_wysunieta_pralke(self):
        self.p.slides['wysuw']=600
        self.assertIn('brak dostępu za pralkę',self.p.errors())

    def test_slabe_prowadnice(self):
        self.p.slides['nosnosc_kg']=150
        self.assertIn('nośność prowadnic pralka',self.p.errors())

    def test_podpora_na_wpuscie(self):
        self.p.water['WP1']['xy']=[13005,-6290]
        self.assertIn('podpora na wpuście pralka',self.p.errors())

    def test_wysuw_wymaga_podpor(self):
        # Bez podpór zapas poniżej 1,5, dlatego są elementem rozwiązania.
        self.assertLess(self.p.statecznosc('pralka'),1.5)
        self.p.f['agd']['wysuw']['podpora_od_krawedzi']=420
        self.assertIn('podpora nie trzyma pralka',self.p.errors())

    def test_uchwyt_przy_scianie(self):
        self.p.f['technika']['szafka']['blenda']=20
        self.assertIn('uchwyt uderza w ścianę',self.p.errors())

    def test_prawy_front_szerzej_niz_90(self):
        self.p.f['technika']['szafka']['kat_otwarcia']=[90,90]
        self.assertIn('droga szafka i RPral',self.p.errors())


if __name__ == '__main__':
    unittest.main()
