from pathlib import Path
import sys,copy,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from kontrola import *
class D01(unittest.TestCase):
 def test_baza(self):
  verify(points,circ,cabs)
  self.assertEqual(len(points),436)
  self.assertEqual(len(rooms),22)
  self.assertFalse([r for r in distances() if r[-1]=='sprawdzić'])
 def test_duplikat(self):
  with self.assertRaises(AssertionError):verify(points+[points[0]],circ,cabs)
 def test_tor(self):
  t=copy.deepcopy(cabs);del t['D-GN89']
  with self.assertRaises(AssertionError):verify(points,circ,t)
 def test_funkcja(self):
  t=copy.deepcopy(cabs);t['C088'][4]='230 V'
  with self.assertRaises(AssertionError):verify(points,circ,t)
 def test_sauna(self):
  self.assertEqual(circ['RP1-Q21'][7],6)
  self.assertEqual(circ['RG-Q02'][7],6)
  with self.assertRaises(AssertionError):verify(points,{**circ,'QT':[]},cabs)
 def test_listwa(self):
  t=copy.deepcopy(cabs);t['C074'][1]='LS01'
  with self.assertRaises(AssertionError):verify(points,circ,t)
 def test_gniazda(self):
  self.assertEqual([pts['GN'+str(k)][1] for k in (81,82,83,89,90,91)],['1.11','1.10','1.13','1.05','1.05','1.08'])
  self.assertNotIn('K3',pts)
  self.assertEqual(pts['GN86'][10],pts['K2'][10])
 def test_pelna_moc(self):
  self.assertGreater(loadcase()[0][5],32)
  self.assertGreater(loadcase()[1][5],40)
 def test_sceny(self):
  for scena,s in i['sceny'].items():
   poziomy={}
   for k,v in s.items():
    ch=pts[k][8]
    self.assertTrue(0<=v<=1)
    if ch.startswith('IO'):self.assertIn(v,(0,1))
    self.assertEqual(poziomy.setdefault(ch,v),v)
 def test_lancuch(self):
  from polaczenia import path,paths_d01
  self.assertEqual(path('C465')[:2],('R-AUT → C417 → KL25 → C465 → KL26',21))
  self.assertEqual(path('D-GN89')[2],'C370')
  self.assertEqual({r[0] for r in paths_d01()},set(pts))
 def test_rezerwa(self):
  from tabele import sheetrows
  a=sheetrows()['Rezerwa 30 proc'][1:]
  self.assertEqual({r[0] for r in a if r[6]},{'RPral/PWM2','R-AUT/PWM1','R-AUT/DIM1','RP1/DM1','RP1/DM2'})
  self.assertEqual(a[-1][2:5],[264,143,121])
 def test_osie(self):
  self.assertEqual(len(furn),len(set(r[0] for r in furn)))
  self.assertNotIn('E03',[r[0] for r in furn])
  self.assertEqual(next(r for r in furn if r[0]=='L02')[3:7],[16620,-10980,17620,-9980])
  self.assertEqual(sum(r['q'] for r in vents.values() if r['rodzaj']=='nawiew'),480)
  self.assertEqual(sum(r['q'] for r in vents.values() if r['rodzaj']=='wywiew'),480)
if __name__=='__main__':unittest.main(verbosity=2)

