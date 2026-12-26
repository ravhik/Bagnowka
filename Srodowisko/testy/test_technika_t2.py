"""Strych techniczny 2.07 i szafa RP1 (P-242…P-250): dobór, dostęp, kolizje i zgodność z budynek.yaml."""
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
        s=T2.T['skrzynki'];tr=T2.czytaj(T2.INST/'trasy_parter.yaml')['kanaly'];po=T2.T['rury90']
        for k,v in s.items():
            for g in v['obsluguje']:
                if g in tr or g in po:
                    self.assertTrue(T2.rzut(v['box']).buffer(1).covers(T2.Point((tr.get(g) or po[g][0])[0][:2])),(k,g))

    def test_kanaly_w_budynku_jak_w_danych(self):
        k=T2.BUD['instalacje']['kanaly'];n={'OKAP':'OKAP','WYRZ':'EHA','NAW-P':'SUP-P','WYW-P':'ETA-P'}
        for a,b in n.items():
            self.assertEqual([[x,y,z-T2.P0] for x,y,z in k[a]['pkt']],T2.T['kanaly'][b]['pkt'],a)
        for g,r in T2.T['rury90'].items():
            for i,p in enumerate(r):
                self.assertEqual([[x,y,z-T2.P0] for x,y,z in k['R-'+g+('ab'[i] if len(r)>1 else '')]['pkt']],p,g)

    def test_wykrywa_kanal_w_ociepleniu(self):
        # P-247: kanał podniesiony do warstwy ocieplenia, wyrzutnia za blisko krawędzi dachu
        p=T2.T['rury90']['N-2.04'][0];q=T2.T['kanaly']['EHA']['pkt'];a,b=p[3][2],q[-1][0]
        try:
            p[3][2]=3230;q[-1][0]=2950
            zle={k[0] for k in T2.kontrole() if not k[4]}
            self.assertTrue({'odstęp od skosu','wyrzutnia od krawędzi dachu'}<=zle,zle)
        finally:p[3][2]=a;q[-1][0]=b

    def test_wykrywa_kanal_poza_tunelem_i_pionem(self):
        # P-250: za niski blat siedziska, za wąski pion
        n=T2.T['nad_sufitem'];w,x=n['tunel']['wierzch'],n['pion']['x'][1]
        try:
            n['tunel']['wierzch']=300
            self.assertIn('pion SP12a',{k[0] for k in T2.kontrole() if not k[4]})
            n['tunel']['wierzch']=w;n['pion']['x'][1]=3600
            self.assertIn('tunel i pion: boki',{k[0] for k in T2.kontrole() if not k[4]})
        finally:n['tunel']['wierzch']=w;n['pion']['x'][1]=x

    def test_rp1_w_strychu(self):
        # decyzja inwestora 26.12.2026: drzwi szafy nie mogą być od holu
        b=T2.T['RP1']['box'];self.assertEqual(T2.BUD['instalacje']['urzadzenia']['RP1']['pom'],'2.07')
        drzwi=[q.bbox() for q in T2.bryly()['RP1'] if q.nazwa in ('front','skrzydlo')]
        self.assertTrue(drzwi and all(m[1][1]<=b[1]+5 for m in drzwi))
        self.assertNotIn('SP12b',T2.BUD['sciany'])

    def test_warstwa_podlogi(self):
        # P-248: skrzyżowania w izolacji podłogi mieszczą się w 140 mm; dawna trasa magistrali jest wykrywana
        import warstwa_podlogi as W
        self.assertEqual([k for k in W.kontrole() if not k[1]],[])
        P=W.C.Y('poddasze_co_PD11.yaml');P=dict(P,magistrale_co={'Z':[[4840,9100],[4840,11200],[8970,11200]],'P':[[4900,9040],[4900,11140],[9040,11140]]},magistrala_natynkowa={'od_x':9280,'h':[100,180]})
        stare=W.C.Y;W.przewody.cache_clear()
        try:
            W.C.Y=lambda n:P if n=='poddasze_co_PD11.yaml' else stare(n)
            self.assertGreater(W.nalozenia()[0][0],140)
        finally:W.C.Y=stare;W.przewody.cache_clear()

    def test_wykrywa_bledy(self):
        b=T2.T['RP1']['box'];z=b[4]
        try:
            b[5]=2050
            self.assertTrue([q for q in T2.kontrole() if not q[4] and q[0].startswith('RP1')])
        finally:b[5]=1680

if __name__=='__main__':unittest.main()
