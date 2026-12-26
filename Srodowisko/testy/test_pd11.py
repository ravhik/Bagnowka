"""Regresje wody, sauny, szafy RP1 i okien poddasza. Podłogówka: test_podlogowka_dom.py."""
import sys,unittest,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'narzedzia/pd10'))
import yaml
from shapely.geometry import LineString,box
from dane_pd10 import ROOT
C=yaml.safe_load((ROOT/'01_Baza_Domu/instalacje/poddasze_co_PD11.yaml').read_text('utf8'))
BUD=yaml.safe_load((ROOT/'01_Baza_Domu/budynek.yaml').read_text('utf8'))

class PD11(unittest.TestCase):
    def test_kanaly_obok_komina(self):
        """Kanały Ø90 poddasza co najmniej 150 mm od trzonu komina (P-244)."""
        import yaml
        from pathlib import Path
        from shapely.geometry import LineString, box
        r = Path(__file__).resolve().parents[2] / "01_Baza_Domu"
        kom = [box(*q) for q in yaml.safe_load((r / "budynek.yaml").read_text("utf8"))["dach"]["komin"]["rdzen"]]
        T = yaml.safe_load((r / "instalacje/strych_techniczny.yaml").read_text("utf8"))
        went = {k: q for k, v in T["rury90"].items() for q in v}
        went |= {k: v["pkt"] for k, v in T["kanaly"].items()}
        for k, q in went.items():
            l = LineString([p[:2] for p in q])
            self.assertGreaterEqual(min(l.distance(b) for b in kom) - 45, 150, k)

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
        self.assertGreaterEqual(b.bounds[3]-b.bounds[1],1000)      # P-243: pas holu przed szafą
        self.assertGreaterEqual(12925-11805-C['T04_dx'],1000)

    def test_okna_nisko_nad_podloga(self):
        # P-196, WT 2002 § 301: poniżej 0,85 m tylko pole stałe
        for k,o in BUD['otwory'].items():
            if o['kond']==1 and o['typ']=='okno' and 'RU' in o['podtyp'] and o['z'][0]-3230<850:
                self.assertGreaterEqual(o.get('slemie',0)-3230,850,k)

    def test_kanal_okapu(self):
        # P-202: przepust ma pole bez rur, a kanał nie wchodzi w centralę ani skrzynki
        u=BUD['instalacje'];K=u['kanaly']['OKAP']
        P=yaml.safe_load((ROOT/'01_Baza_Domu/instalacje/podlogowka_poddasze.yaml').read_text('utf8'))['przejscia']
        self.assertTrue(any(box(*v[:4]).covers(LineString([K['pkt'][0][:2],[2910,-12270]])) for v in P))
        # P-250: pod centralą kanał przechodzi z luzem, w skrzynki i rozdzielacz nie wchodzi w ogóle
        for n in ('AHU','WP','NP','WG','NG','CO03'):
            x,y,z,x2,y2,z2=u['urzadzenia'][n]['box']
            for a,b in zip(K['pkt'],K['pkt'][1:]):
                if LineString([a[:2],b[:2]]).buffer(K['d']/2).intersects(box(x,y,x2,y2)):
                    self.assertTrue(max(a[2],b[2])+K['d']/2<z or min(a[2],b[2])-K['d']/2>z2,n)

    def test_szafa_RP1(self):
        x,y,z,u,v,h=BUD['instalacje']['urzadzenia']['RP1']['box']
        self.assertEqual([x,-v,u,-y],C['RP1'])
if __name__=='__main__':unittest.main()
