"""Regresje przebudowy poddasza. Po buduj.py bim scena."""
from pathlib import Path
import sys,unittest,json
import numpy as np
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'Srodowisko/narzedzia/pd10'))
import buduj
from sprawdz_pd10 import kontrola,proby,pts,V,OUT,sym
from bagnowka.obiekty import zapasy

class Poddasze(unittest.TestCase):
    def test_osie_zrodlowe_wentylacji(self):
        from punkty_pd10 import ins,IS
        pw=json.loads((IS/'inst.json').read_text('utf8'))['vent']
        self.assertEqual(ins['vent'],pw)
        for i,a in enumerate(pw):
            if a['pom'].startswith('2.'):
                k=('N-' if a['rodzaj']=='nawiew' else 'W-')+a['pom']
                self.assertIsNot(ins['vent'][i],V[k])

    def test_sonda_miedzy_rurami(self):
        from san_pd10 import co,Point
        sonda=Point(*pts['TP06'][2:4])
        for nitka in [-6350,-6450]:
            self.assertTrue(co['04'][3].covers(Point(sonda.x,nitka)))
        self.assertAlmostEqual(co['04'][3].distance(sonda),50)

    def test_osprzet_biurka(self):
        for gn,lan in [('GN36','LAN04'),('GN39','LAN05'),('GN41','LAN06'),('GN69','LAN06')]:
            a,b=sym[gn][0].bbox()
            c,d=sym[lan][0].bbox()
            self.assertGreaterEqual(max(a[1]-d[1],c[1]-b[1]),5)

    def test_pola(self):
        self.assertEqual([a for a in kontrola() if a[-1]!='OK'],[])
        self.assertEqual([a for a in proby() if a[-1]!='OK'],[])

    def test_wykrywa_anemostat_na_skosie(self):
        a=V['N-2.05']
        xy=a['xy']
        try:
            a['xy']=[15500,-10300]
            self.assertTrue(any(r[0]=='anemostat / płaszczyzna' and r[-1]=='BŁĄD' for r in kontrola()))
        finally:a['xy']=xy

    def test_wykrywa_gniazdo_za_ekranem(self):
        cc=sym['GN36'];pt=pts['GN36'];pts['GN36']=(*pt[:4],920,*pt[5:])     # reguła dotyczy gniazd nad blatem
        try:
            sym['GN36']=[q.T(None,[0,400,0]) for q in cc]
            self.assertTrue(any(r[0]=='ramka poza ekranem' and r[-1]=='BŁĄD' for r in kontrola()))
        finally:sym['GN36']=cc;pts['GN36']=pt

    def test_wykrywa_niestandardowa_wysokosc(self):
        # P-256: gniazda H 300, włączniki H 1100
        stary=pts['KL19'];pts['KL19']=(*stary[:4],1050,*stary[5:])
        try:self.assertTrue(any(r[:2]==['wysokość osprzętu','KL19'] and r[-1]=='BŁĄD' for r in kontrola()))
        finally:pts['KL19']=stary
        self.assertFalse(any(r[0]=='wysokość osprzętu' and r[-1]!='OK' for r in kontrola()))

    def test_wnekowa_polka(self):
        self.assertTrue(zapasy(180,105,200,'sloiki',81))

    def test_okna_w_modelu(self):
        # Siatka PZ6 pochodzi bezpośrednio z IfcOpenShell, po odjęciu otworów.
        mesh=json.loads((OUT/'_robocze/siatki.json').read_text('utf8'))
        fragments=[np.array(v)[f][:,:,1:] for k,_,_,v,f in mesh if k=='Mur.PZ6']
        self.assertTrue(fragments)
        for y in [-7.485,-9.485]:
            for dy in [-.42,0,.42]:
                for z in [.45,1.4,2.0]:
                    t=np.concatenate(fragments)-[y+dy,z]
                    c=t[:,:,0]*np.roll(t[:,:,1],1,1)-t[:,:,1]*np.roll(t[:,:,0],1,1)
                    self.assertFalse(((c.min(1)>=0)|(c.max(1)<=0)).any(),(y+dy,z))

    def test_ifc(self):
        q=json.loads((OUT/'Kontrola/IFC.json').read_text('utf8'))
        self.assertEqual(q['EXPRESS'],0)
        self.assertTrue(all(q['IDS'].values()))
        self.assertFalse(q['powtorzone'] or q['braki'])
        self.assertEqual(q['pomieszczenia'],22)

if __name__=='__main__':unittest.main()
