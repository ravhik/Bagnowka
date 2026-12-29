"""T1 • sprawdzenia pomieszczenia i kontrolowane uszkodzenia modelu."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'narzedzia/pt2'))
from shapely.affinity import translate
from technika_t1 import (C, CONFIG, WK, P, R, SLEEVES, STOPS, SONDY, CABLES, OUTLINE, technical,
                         spatial, distribution, magistrale, sat_inputs, LineString, Point)
from bilans_t1 import H, PD, LOOPS_PD, source, hours, secondary, reserve_tanks, elec, transfer, sat_budget, verify


class Room(unittest.TestCase):
    def test_pasy_obslugi(self):
        self.assertEqual([],spatial())
        self.assertAlmostEqual(OUTLINE.area/1e6,7.6545,places=3)

    def test_rozdzielacz_poza_maszynownia(self):
        # P-193: CO01 i LS01 są w garażu, w 1.14 zostaje zejście magistrali.
        self.assertNotIn('CO01',technical())
        self.assertNotIn('LS01',C['pomocnicze'])
        c=deepcopy(C)
        c['podejscia']['ROZ-Z'][2][-1][0]-=90
        self.assertIn('ROZ-Z / magistrala',spatial(cfg=c))

    def test_wniesienie_z_klamka(self):
        self.assertEqual(STOPS[0][0]-R['cwu_przewoz']/2-918,8)
        plan=technical()
        plan['ZAS']=plan['ZAS'].buffer(25)
        self.assertIn('D3 / średnica',spatial(plan))
        plan=technical()
        plan['ZM']=translate(plan['ZM'],xoff=-600)
        self.assertIn('D3 / ZM',spatial(plan))

    def test_nad_szafa_i_pod_belka(self):
        config=deepcopy(C)
        config['trasy']['ZM-W'][2][0]=[300,-8000]
        self.assertIn('ZM-W / nad szafą',spatial(cfg=config))
        config=deepcopy(C)
        config['trasy']['T01-E'][2][2][1]=-8440
        self.assertIn('T01-E / belka',spatial(cfg=config))

    def test_kolizja_w_pionie(self):
        config=deepcopy(C)
        config['podejscia']['SOL-P'][2][0][2]=780
        self.assertTrue(any('SOL-P' in s for s in spatial(cfg=config)))

    def test_kondensat_i_odgalezienia(self):
        for tag in C['trojniki']:
            c=deepcopy(C)
            c['podejscia'][tag][2][0][1]+=15
            self.assertIn(tag+' / trójnik',spatial(cfg=c))

    def test_ruch_i_pomylony_zawor(self):
        pts=deepcopy(P)
        pts['W7'][2]=700
        self.assertIn('W7 poza WODA',spatial(pts=pts))
        self.assertEqual(len(SLEEVES),6)
        for pary in magistrale().values():
            self.assertAlmostEqual(pary[0].distance(pary[1]),80,delta=1)

    def test_mokre_krawedzie(self):
        # T5: SOL w narożniku SE >= 1000 mm od RACK (bez ekranu OD), taca TD pod całym SOL
        cfg=deepcopy(C)
        cfg['pomocnicze']['TD'][0]=2000
        self.assertIn('taca SOL',spatial(cfg=cfg))
        plan=technical()
        plan['SOL']=translate(plan['SOL'],xoff=-200)
        self.assertIn('SOL / RACK ≥ 1000 mm',spatial(plan))

    def test_montaz_osprzetu(self):
        for k in ('PG2','CZ5','DET02'):
            pts=deepcopy(P)
            pts[k][2:4]=pts['PG1'][2:4] if k!='PG2' else [3080,-8430]
            self.assertTrue(spatial(pts=pts),k)
        cfg=deepcopy(C)
        cfg['trasy']['ZG2-C'][2][-1][0]=1810
        self.assertIn('ZG2-C / poza progiem',spatial(cfg=cfg))


class Equipment(unittest.TestCase):
    def test_zrodla_w_katalogu(self):
        from scal_dom import katalog_z_tekstu,D_BAZA
        self.assertIn('HVAC-PC-12',katalog_z_tekstu((D_BAZA/'katalog_produktow.yaml').read_text('utf8'))['produkty'])
        with self.assertRaisesRegex(ValueError,'powtórzone pole zrodlo'):
            katalog_z_tekstu('produkty: {ABC: {zrodlo: a, zrodlo: b}}')
        with self.assertRaisesRegex(ValueError,'bez źródła'):
            katalog_z_tekstu('produkty: {ABC: {kat: test}}')

    def test_com_i_aparaty(self):
        from elektryka_t1 import channels,contacts,panels,led_budget
        din=distribution()[0]
        self.assertEqual(len(panels(din)),105)
        self.assertEqual(len(contacts()),48)
        clone=channels()
        clone.append(['RG/IO1','DO23','dodatkowy odbiornik','test'])
        with self.assertRaisesRegex(ValueError,'COM'):contacts(clone)
        self.assertEqual(sum(r[3] for r in led_budget()),84)
        self.assertTrue(all(r[-2]<3 for r in led_budget()))

    def test_rezerwy(self):
        din,ports,loads=distribution()
        self.assertEqual(loads['RG'],(350,576))
        self.assertEqual(loads['RACK'],(15,22))
        self.assertEqual(loads['PoE W'],(269,400))
        self.assertEqual(loads['SAT Z'],(73,104))
        for key,(n,m) in loads.items():self.assertGreaterEqual(100*(m-n)/m,{'SW-A':10,'SAT Z':20}.get(key,30),key)      # P-310, P-301
        self.assertEqual(len(din),24)
        self.assertEqual(len(set(q[0] for q in din)),24)
        self.assertTrue(all(q[-1]>=5 for q in din))
        self.assertEqual(C['osie_od_dolu']['A'][11-C['montaz_od_gory']['A'].index('A01')],1170)
        self.assertEqual(sum(r[4]=='PoE' for r in ports),17)      # P-290: ZB01 bez portu
        self.assertEqual(sum(r[1].startswith('CAM') for r in ports),10)
        patched=[q[3] for q in ports if q[3]!='park']
        self.assertEqual(len(set(patched)),len(patched))

    def test_za_malo_U_lub_mocy(self):
        for k,v in [('U',20),('poe_W',340),('tyl',240)]:
            config=deepcopy(C)
            config['rack'][k]=v
            with self.assertRaises(ValueError):distribution(config)

    def test_podwojne_u_i_din(self):
        config=deepcopy(C)
        config['rack_u'].append([6,1,'inny serwer',320])
        with self.assertRaisesRegex(ValueError,'U '):distribution(config)
        config=deepcopy(C)
        config['rg_t1b']['A'][0][3]=20
        with self.assertRaisesRegex(ValueError,'rzędu'):distribution(config)

    def test_w7_niezalezny(self):
        for k in [1,2,3,4,5,6,9]:
            config=deepcopy(C)
            config['satel']['wyjscia_w7'][0]=k
            with self.assertRaisesRegex(ValueError,'W7'):distribution(config)
        base=sat_inputs()
        self.assertEqual(sum(k in ('Z39','Z41','Z49') for k,*_ in base),3)
        for k,val in [('centrala',64),('ekspandery',7)]:
            config=deepcopy(C)
            config['satel'][k]=val
            with self.assertRaisesRegex(ValueError,'SAT'):distribution(config)

    def test_wyrownanie_swiatla(self):
        c=deepcopy(C)
        c['pwm_t1']['R-AUT/PWM2']['kanaly'].extend(['a','b','c','d'])
        with self.assertRaisesRegex(ValueError,'PWM'):distribution(c)
        c=deepcopy(C)
        c['przydzial_t1']['R-AUT/DIM2'][1][2]='IO1.DO09'
        with self.assertRaisesRegex(ValueError,'DIM'):distribution(c)

    def test_rama_sat(self):
        a=sat_budget()
        self.assertEqual((a['base'],a['max'],round(a['available']),a['alarm']),(515,1270,577,730))
        self.assertLess(a['odb_alarm']+a['base'],2000)
        cfg=deepcopy(C)
        cfg['satel']['odbiory']['TSD-1'][1]=50
        with self.assertRaisesRegex(ValueError,'odbiory SAT'):sat_budget(cfg)
        cfg=deepcopy(C)
        cfg['satel']['kaseta']['ETHM'][0]=99
        with self.assertRaisesRegex(ValueError,'luz SAT'):sat_budget(cfg)
        cfg=deepcopy(C)
        cfg['satel']['zasilanie']['bateria_Ah']=7
        with self.assertRaisesRegex(ValueError,'zasilanie SAT'):sat_budget(cfg)

    def test_krzywa_ups_i_szyny(self):
        e=elec()
        self.assertEqual((e['test'],e['minutes'],e['tref']),(700,13,37))
        c=deepcopy(C)
        c['energia']['UPS_min']=20
        with self.assertRaisesRegex(ValueError,'czas'):elec(c)
        c=deepcopy(C)
        c['rack']['front_U1_4']=75
        with self.assertRaisesRegex(ValueError,'głębokość UPS'):distribution(c)
        c=deepcopy(C)
        c['energia']['IT_W']['NVR']+=270
        with self.assertRaisesRegex(ValueError,'poza tabelą'):elec(c)

    def test_ups_i_cieplo(self):
        watts=elec()
        self.assertAlmostEqual(watts['usable'],7.98336)
        self.assertAlmostEqual(watts['heat'],watts['grid']-watts['poe'])
        self.assertLess(watts['vent'],watts['heat'])
        for key in ['W20_W','UPS_W','chlodzenie_jawne_W']:
            c=deepcopy(C)
            c['energia'][key]=500
            with self.assertRaises(ValueError):elec(c)


class Heat(unittest.TestCase):
    def test_ozc_z_garazem(self):
        self.assertAlmostEqual(H['co'],9.9711)
        self.assertAlmostEqual(H['daily'],254.3064)
        self.assertAlmostEqual(H['hours'],21.4422)
        worst=next(a for a in hours() if a[:2]==(24,12))
        self.assertLess(worst[-2],0)

    def test_co01_i_p1(self):
        # P-193, P-194: te same pętle co arkusze CO, osiem w garażu i dziewięć w pralni.
        n=[sum(r[0].startswith(k) for r in H['loops']) for k in ('CO01','CO02')]
        self.assertEqual((n,len(LOOPS_PD)),([8,9],13))
        # dobór P1 zapisany na arkuszach T1: 1,6 m³/h przy 3,8 m
        self.assertLessEqual(sum(H['flows'])/1000,1.6)
        self.assertGreater(sum(H['flows'])/1000,1.4)
        self.assertLessEqual(secondary()['criterion'],3.8)
        self.assertTrue(all(v>0 for v in PD.values()))

    def test_baza_zgodna_z_petlami(self):
        import podlogowka_baza as Z
        self.assertEqual(Z.tekst().encode('utf8'),Z.PLIK.read_bytes())

    def test_dz(self):
        s=source()
        self.assertEqual(len(s['collectors']),3)
        self.assertLess(s['content'],650)
        self.assertGreater(s['content'],600)
        self.assertAlmostEqual(s['load'],31.11,2)
        self.assertEqual(sum(v[-1] is None for v in s['losses']),9)
        self.assertLess(reserve_tanks()[2][-2],0)
        self.assertGreater(reserve_tanks()[-1][-2],0)
        self.assertEqual(verify()['NW_DZ_min_l'],39.0)

    def test_tr_114(self):
        self.assertLess(transfer()['speed'],1)
        c=deepcopy(C)
        c['trasy']['TR-114'][0]=450                      # kratka za półką podblatową spiżarni
        with self.assertRaisesRegex(ValueError,'półka'):transfer(c)


if __name__=='__main__':unittest.main()
