"""P-331: sterowanie strefy dziennej zgodne z bazą, modułami i geometrią; celowe błędy muszą zostać wykryte."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'narzedzia/pt2'))
import sterowanie_dzienna as D

S, P, I, A = D.wczytaj()


class Sterowanie(unittest.TestCase):
    def blad(self, regula, f):
        q = [copy.deepcopy(x) for x in (S, P, I, A)]
        f(*q)
        self.assertIn(regula, {e[1] for e in D.kontrola(*q)})

    def test_dane(self):
        self.assertEqual(D.kontrola(S, P, I, A), [])

    def test_dokument_aktualny(self):
        self.assertEqual(D.DOK.read_text(encoding='utf8'), D.dokument(S, P, A))

    def test_mechanizm(self):
        self.blad('SD-01', lambda s, *_: s['punkty']['KL25']['moduly'][0].update(mech='TEW4.01'))

    def test_adres(self):
        self.blad('SD-02', lambda s, p, *_: p['KL25'].__setitem__(5, p['KL25'][5].replace('DI17', 'DI23')))

    def test_raster(self):
        self.blad('SD-03', lambda s, *_: s['punkty']['KL10']['moduly'][1]['poz'].__setitem__(2, 1080))

    def test_zaslona(self):
        """Położenie z rev2 (X 8790) było za zasłoną."""
        self.blad('SD-04', lambda s, *_: (s['punkty']['KL25'].update(pom='1.10'), [m['poz'].__setitem__(slice(0, 2), [8790, -13185]) for m in s['punkty']['KL25']['moduly']]))

    def test_pod_panelem(self):
        def f(s, *_):
            for m in s['punkty']['KL10']['moduly']:
                m['poz'][1] = -10380
        self.blad('SD-04', f)

    def test_jeden_kabel(self):
        self.blad('SD-05', lambda s, *_: s['punkty']['KL25'].update(kable={'C417': [f'k{i}' for i in range(1, 9)]}))

    def test_zapas_zyl(self):
        """P-332: sześć klawiszy na jednym Cat.6 zostawiało jedną wolną żyłę."""
        def f(s, p, *_):
            s['punkty']['KL10'].update(kable={'C082': [f'k{i}' for i in range(1, 7)], 'C507': ['k7', 'k8']})
        self.blad('SD-05', f)

    def test_bez_pola_czujnika(self):
        """P-333, decyzja inwestora: w ramce tylko klawisze, czujnik w puszce pod klawiszem; bez KL11, KL24 jeden klawisz LED."""
        self.blad('SD-09', lambda s, *_: s['punkty']['KL10']['moduly'].append({'mech': 'TS09 (zaślepka)', 'poz': [11525, -10034, 1029]}))
        self.blad('SD-09', lambda s, p, *_: p['TS08'].__setitem__(3, -13442))
        self.assertNotIn('KL11', P)
        self.assertEqual(D.klawisze(S['punkty']['KL24']), {'k1': 'LED'})

    def test_sciana_z_tabletem(self):
        """P-334 (W8): przy zaobleniu R 80 mm PIR04 (H 2350) nad KL10 (H 1315/1386), obok HA1 (H 1350), GN92 pod parą, W3 na osi -10984."""
        self.assertEqual(P['PIR04'][3], P['KL10'][3])
        self.assertEqual(P['W3'][3], -10984)
        self.assertGreaterEqual(abs(P['KL10'][3] - P['HA1'][3]), 300)

    def test_bryla(self):
        self.blad('SD-08', lambda s, p, i, a: next(q for q in i['punkty'] if q['id'] == 'KL25')['par']['moduly'].pop())

    def test_lista(self):
        self.blad('SD-07', lambda s, *_: s['lista_RAUT'].pop())

    def test_ogrod_z_klawisza(self):
        """P-332: KL26.2 długo nie gasi kuchni, zdarzenie trafia do RG/IO1, a drzewa świecące od zmierzchu nie blokują Kolacji."""
        import ogrod_esphome as G
        K = D.ROOT / '02_Kondygnacje/01_Parter/1.10_Jadalnia_schody/03_instalacje/SmartHome_ESPHome'
        for f in ('r-aut-io1.yaml', 'r-aut-pwm1.yaml'):
            t = (K / f).read_text('utf8').split('    id: kl26_k2\n')[1].split('  - platform:')[0]
            self.assertNotIn('on_press', t)
            self.assertIn('light.turn_off: ku', t.split('at least 0.6s')[0])
            self.assertEqual('scena: ogrod' in t, 'io1' in f)
        a = (K / 'ha_automatyzacje.yaml').read_text('utf8')
        self.assertIn('scena: ogrod', a)
        self.assertIn(G.PRZYCISK, a)
        self.assertEqual(G.kontrola(), [])
        s = G.dane()
        self.assertFalse(set(s['w_domu']['gasi_gdy']) & set(s['samo']['grupy']))

    def test_blokada(self):
        self.blad('SD-06', lambda s, p, i, a: i['moduly_io'][0].update(assign=i['moduly_io'][0]['assign'].replace('DI21 KT08', 'DI21 —')))


def test_pt03_wzor_hasel_kompletny():
    """P-332: każde !secret z programów w PT03 ma wpis we wzorze, wzór nie zawiera wartości."""
    import re
    from pathlib import Path
    k = Path(__file__).resolve().parents[2] / "03_Projekt_Techniczny_Domu/04_SmartHome_i_Teletechnika/ESPHome"
    uz = {n for f in k.glob("*.yaml") for n in re.findall(r"!secret (\w+)", f.read_text("utf-8"))}
    wz = dict(re.findall(r'^(\w+): "(.*)"$', (k / "secrets.przyklad.yaml").read_text("utf-8"), re.M))
    assert uz and uz == set(wz) and all(v.startswith("WPISAC") for v in wz.values())


if __name__ == '__main__':
    unittest.main()
