"""Regresje całego obiegu CO03 i uzgodnień instalacyjnych poddasza."""
import sys,unittest,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'narzedzia/pd10'))
from obieg import *

class PD11(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tr=zbuduj()
        cls.r=hydraulika(cls.tr)

    def test_warunki(self):
        self.assertEqual([a for a in kontrole(self.tr,self.r) if a[-1]!='OK'],[])

    def test_przeciecie_dojscia_nadciagiem(self):
        t=self.tr.copy()
        for idx in (0,1,2):
            a=list(self.tr['11'])
            a[idx]=LineString([(10800,12000),(10800,15300)])
            t['11']=tuple(a)
            self.assertTrue(any(x[0]=='Oś / obwiednia_K18' and x[-1]=='BŁĄD' for x in kontrole(t,self.r)))

    def test_przeprawa_i_warstwa(self):
        pas=LineString([(8000,13320),(18000,13320)])
        xs=[a.intersection(pas).x for v in self.tr.values() for a in v if a.intersects(pas)]
        self.assertEqual(sorted(xs),[14150,14200,16620,16670])
        for k,(z,s,p) in self.tr.items():
            self.assertEqual(z.coords[-1],s.coords[0])
            self.assertEqual(s.coords[-1],p.coords[-1])
            self.assertGreaterEqual(z.distance(p),REG['rozdzial_EPS_mm'])
        with self.assertRaises(ValueError):luk([(1,1),(200,1),(200,200)],70)

    def test_sciany_i_piony(self):
        b=yaml.safe_load((ROOT/'01_Baza_Domu/budynek.yaml').read_text('utf8'))
        zw=LineString(C['woda']['magistrala'])
        z,p=[LineString(g) for g in C['magistrale_co'].values()]
        self.assertGreaterEqual(z.distance(p),60)
        for g in (z,p,zw,zw.offset_curve(-70),zw.offset_curve(-140),LineString(C['woda']['N2'])):
            self.assertGreaterEqual(g.distance(box(5722,8578,9909,9578)),100)
            for k,v in b['sciany'].items():
                if v['kond']!=1 or v['klasa']!='nosna':continue
                for x,y,u,t in v['rdzen']:self.assertGreaterEqual(g.distance(box(x,-t,u,-y)),30,k)

    def test_sauna(self):
        a=C['sauna']
        self.assertGreaterEqual(math.dist(a['doplyw'][:2],a['czujnik_rezerwa'][:2]),500)
        self.assertGreaterEqual(a['wyciag'][3],6*1.9*1.1*2.02)
        self.assertEqual(a['wyciag'][3]+a['lazienka'][3]-a['doplyw'][3],80)

    def test_sprzet_i_drzwi(self):
        b=box(*C['serwis'])
        self.assertGreater(b.bounds[1],10917+810)
        self.assertGreaterEqual(3130-(13450-b.bounds[0])*math.tan(math.pi/6),2200)
        self.assertGreaterEqual(12925-11805-C['T04_dx'],1000)

    def test_bilans(self):
        self.assertEqual(len(self.r),13)
        for i,phi,_,cap,br,*reszta in bilans(self.r):
            if i==3:self.assertLess(br,H['W14'])
            else:self.assertGreater(cap,phi)
            if i in (3,7):self.assertEqual(reszta[1],0)

if __name__=='__main__':unittest.main()
