"""Strych techniczny 2.07 i szafa RP1 (P-242…P-251): dobór, dostęp, kolizje i zgodność z budynek.yaml."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'narzedzia/pt2'))
import technika_t2 as T2

class Strych(unittest.TestCase):
    def test_porzadek_osprzetu_strychu(self):
        """P-254: lampy i czujki 2.07 w jednej linii i rytmie, gniazda na jednej wysokości."""
        import yaml
        from pathlib import Path
        p = next((Path(__file__).resolve().parents[2] / "02_Kondygnacje/02_Poddasze").glob("2.07*/pokoj.yaml"))
        P = {k: a["xyz"] for k, a in yaml.safe_load(p.read_text(encoding="utf8"))["punkty"].items()}
        x = [P[k][0] for k in ("PG2a", "CZ6", "PG2b", "DET08", "PG2c")]
        self.assertEqual({b - a for a, b in zip(x, x[1:])}, {1000})
        self.assertEqual(len({tuple(P[k][1:]) for k in ("PG2a", "CZ6", "PG2b", "DET08", "PG2c")}), 1)
        rp = T2.T["RP1"]["box"]
        self.assertEqual(P["PG2b"][0], (rp[0] + rp[3]) / 2)
        self.assertEqual({P[k][2] for k in ("GN87", "GN47", "GN65", "GN49")}, {1050})
        self.assertEqual(rp[0] - P["GN47"][0], P["GN49"][0] - rp[3])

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
                    for l in tr.get(g) or [po[g][0]]:
                        self.assertTrue(T2.rzut(v['box']).buffer(1).covers(T2.Point(l[0][:2])) or g in T2.czytaj(T2.INST/'trasy_parter.yaml')['trojniki'],(k,g))

    def test_kanaly_w_budynku_jak_w_danych(self):
        k=T2.BUD['instalacje']['kanaly'];n={'WYRZ':'EHA','NAW-P':'SUP-P','WYW-P':'ETA-P',**{q:q for q in ('SUP','ETA','N-S2','N-M04','N-M07','W-E1','W-E2')}}
        self.assertNotIn('OKAP',k)                         # P-324: okap pracuje jako pochłaniacz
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
        self.assertTrue(drzwi and all(m[1][1]<=b[1]+30 for m in drzwi))
        # P-251: szafa natynkowa, żadna bryła nie wchodzi w ścianę SP08; otwarte skrzydła mieszczą się pod skosem
        self.assertTrue(all(q.bbox()[1][1]<=-10947 for q in T2.bryly()['RP1']))
        self.assertTrue(all(T2.skos(v[1])-v[2]>=40 for q in T2.bryly()['RP1'] if q.nazwa=='skrzydlo' for v in q.V))
        self.assertNotIn('SP12b',T2.BUD['sciany'])

    def test_wykrywa_szafe_we_wnece_i_drzwi_w_skosie(self):
        # P-251: ściana SP08 ma 120 mm, szafa 165; szafa wyżej o 120 nie otworzy drzwi
        b=T2.T['RP1']['box'];stare=list(b)
        try:
            b[1],b[4]=-10983,-10818
            self.assertIn('RP1: natynkowo, nie wchodzi w ścianę SP08',{k[0] for k in T2.kontrole() if not k[4]})
            b[:]=stare;b[2]+=120;b[5]+=120
            self.assertIn('RP1: róg drzwi pod skosem przy otwieraniu',{k[0] for k in T2.kontrole() if not k[4]})
        finally:b[:]=stare

    def test_kable_poddasza(self):
        # P-253: kable mieszczą się na trasie i omijają kanały, jętki i ściany nośne; błędna trasa jest wykrywana
        import kable_poddasza as K
        self.assertEqual([q for q in K.kontrole() if q[2]<q[3]],[])
        s=K.K['wejscie']['szczelina'];st=list(s);p=K.K['galezie']['2.05']['pkt'];sp=[list(q) for q in p]
        try:
            s[:]=[2900,-8715,2980,-8645]                     # dawne miejsce, w kanale wyrzutu
            self.assertTrue([q for q in K.kontrole() if q[2]<q[3] and 'EHA' in q[1]])
            s[:]=st;p[:]=[[12740,-7700,2650],[15320,-7700,2700],[15320,-9400,2700]]
            self.assertTrue([q for q in K.kontrole() if q[2]<q[3] and 'N-2.04' in q[1]])
        finally:s[:]=st;p[:]=sp

    def test_odplywy_pod_jastrychem(self):
        # P-253: odpływ wanny leżał w jastrychu
        import warstwa_podlogi as W
        P=W.C.Y('poddasze_co_PD11.yaml');stare=W.C.Y
        Q=dict(P,os_odplywu=dict(P['os_odplywu'],W1=-60))
        try:
            W.C.Y=lambda n:Q if n=='poddasze_co_PD11.yaml' else stare(n)
            self.assertTrue([q for q in W.odplywy() if q[2]<q[3]])
        finally:W.C.Y=stare

    def test_wykrywa_zabudowe_w_drzwiach_i_nieotwierane_drzwi(self):
        # P-252: ściana-szafa nie zasłania drzwi do strychu, jej skrzydło otwiera się pod skosem
        Z=T2.T['zabudowa'];f=list(Z['front_x']);h=Z['drzwi']['h'][1]
        try:
            Z['front_x']=[4180,4196]
            self.assertIn('zabudowa nie wchodzi w otwór D-2.07',{k[0] for k in T2.kontrole() if not k[4]})
            Z['front_x']=f;Z['drzwi']['h'][1]=1600
            self.assertIn('drzwi centrali pod skosem po otwarciu',{k[0] for k in T2.kontrole() if not k[4]})
        finally:Z['front_x']=f;Z['drzwi']['h'][1]=h

    def test_wykrywa_tlumik_i_klape(self):
        # P-326, P-330: tłumik w kanale obok i klapa pod regałem muszą zostać wykryte
        zle=lambda:[k for k in T2.kontrole() if not k[4]]
        self.assertEqual(zle(),[])
        t=T2.T['tlumiki']['TL-M07'];o=[list(q) for q in t['os']]
        q=T2.T['skrzynki']['S2']['klapa'];kl=list(q)
        try:
            t['os']=[[a-120,*r] for a,*r in o]
            self.assertTrue([k for k in zle() if 'TL-M07' in str(k)])
            t['os']=o;q[:]=[kl[0]-400,kl[1],kl[2]-400,kl[3]]
            self.assertTrue([k for k in zle() if k[0]=='klapa wolna od mebli'])
        finally:t['os']=o;q[:]=kl

    def test_ciche_pokoje_osobno(self):
        # decyzja inwestora 29.12.2026: gabinet i sypialnia mają własne rozdzielacze i tłumiki
        for k,p in (('M04','N-1.04'),('M07','N-1.07')):
            self.assertIn('TL-'+k,T2.T['tlumiki'])
            import cad_instalacje_dom as C
            from shapely.geometry import box
            b=box(*[T2.T['skrzynki'][k]['box'][j] for j in (0,1,3,4)]).buffer(80)
            self.assertEqual({n for n,L in C.kanaly().items() if any(l.buffer(69).intersects(b) and b.contains(__import__('shapely').Point(l.coords[0])) for l in L)},{p})

    def test_serwis_centrali_bez_kolizji(self):
        # P-251: wysunięte filtry, wymiennik i osoba nie przenikają paneli ani skosu
        for k,cz in T2.bryly_serwis().items():
            for q in cz:
                for v in q.V:self.assertGreater(T2.skos(v[1])-v[2],20,k)

    def test_warstwa_podlogi(self):
        # P-248: skrzyżowania w izolacji podłogi mieszczą się w 140 mm; dawna trasa magistrali jest wykrywana
        import warstwa_podlogi as W
        self.assertEqual([k for k in W.kontrole() if not k[1]],[])
        P=W.C.Y('poddasze_co_PD11.yaml');P=dict(P,magistrale_co={'Z':[[4840,9100],[4840,11200],[8970,11200]],'P':[[4900,9040],[4900,11140],[9040,11140]]})
        stare=W.C.Y;W.przewody.cache_clear()
        try:
            W.C.Y=lambda n:P if n=='poddasze_co_PD11.yaml' else stare(n)
            self.assertTrue([k for k in W.kontrole() if not k[1]])
        finally:W.C.Y=stare;W.przewody.cache_clear()

    def test_wykrywa_bledy(self):
        b=T2.T['RP1']['box'];z1=b[5]
        try:
            b[5]=2050
            self.assertTrue([q for q in T2.kontrole() if not q[4] and q[0].startswith('RP1')])
        finally:b[5]=z1

if __name__=='__main__':unittest.main()
