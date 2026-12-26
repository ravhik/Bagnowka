"""Strych techniczny 2.07 i szafa RP1 (P-242…P-246): dobór, dostęp, kolizje i zgodność z budynek.yaml."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'narzedzia/pt2'))
import technika_t2 as T2

class Strych(unittest.TestCase):
    def test_kontrole(self):
        self.assertEqual([q for q in T2.kontrole() if not q[4]],[])

    def test_zgodnosc_z_budynkiem(self):
        u=T2.BUD['instalacje']['urzadzenia'];T=T2.T
        dane={'AHU':T['centrala']['box'],'CO03':T['rozdzielacz']['box'],'RP1':T['RP1']['box'],**{k:v['box'] for k,v in T['skrzynki'].items()}}
        for k,b in dane.items():
            self.assertEqual(u[k]['box'],[*b[:2],b[2]+T2.P0,*b[3:5],b[5]+T2.P0],k)

    def test_trasy_zaczynaja_sie_w_skrzynkach(self):
        s=T2.T['skrzynki'];tr=T2.czytaj(T2.INST/'trasy_parter.yaml')['kanaly'];po=T2.czytaj(T2.INST/'poddasze.yaml')['wentylacja']
        for k,v in s.items():
            for g in v['obsluguje']:
                if g in tr or g in po:
                    self.assertTrue(T2.rzut(v['box']).covers(T2.Point((tr.get(g) or po[g])[0])),(k,g))

    def test_wykrywa_bledy(self):
        b=T2.T['RP1']['box'];z=b[4]
        try:
            b[5]=2050
            self.assertTrue([q for q in T2.kontrole() if not q[4] and q[0].startswith('RP1')])
        finally:b[5]=1800

if __name__=='__main__':unittest.main()
