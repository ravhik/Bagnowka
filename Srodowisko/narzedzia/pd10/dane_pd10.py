"""Scalenie pokoi z geometrią bazową. Wszystkie długości w mm."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[3]
POD = ROOT / '02_Kondygnacje/02_Poddasze'
OUT = ROOT / 'Srodowisko/_build/pd10'
IS = ROOT / '00_Wejscie/Projekt sanitarny/_generator'
REV = ROOT / '00_Wejscie/Projekt wykonawczy rev2/Zestawienia'
DIR = {int(p.name[3]): p for p in POD.glob('2.0*') if p.is_dir()}

def scal(y):
    pokoje = {i: yaml.safe_load((r/'pokoj.yaml').read_text('utf8')) for i,r in sorted(DIR.items())}
    assert set(pokoje)==set(range(1,8))
    y.update(rewizja='PD10', data='2026-12-19', meble={}, wentylacja={}, osie={})
    baza = yaml.safe_load((ROOT/'01_Baza_Domu/budynek.yaml').read_text('utf8'))
    y['technika'] = {k: v['box'] for k, v in baza['instalacje']['urzadzenia'].items() if v['kond']==1 and 'box' in v}
    y['kanaly'] = {'OKAP': baza['instalacje']['kanaly']['OKAP']['pkt']}
    y['sufity_lokalne'][7] = [0, 0, 0, 0, 9999]     # P-251: pole pod dawny wywiew W-2.07 (H 1640 przy drzwiach) zbędne, zawór jest w ścianie-szafie (P-252)
    y['slup'] = baza['dach']['slupki']['Sd-2'][2]
    from pokoj_204 import PALETA
    from pokoj_202 import PALETA as PALETA2
    from pokoj_205 import PALETA as PALETA5
    y['paleta'].update(PALETA)
    y['paleta'].update(PALETA2)
    from hol_201 import PALETA as PALETA1
    y['paleta'].update(PALETA1)
    y['paleta'].update(PALETA5)
    for i, p in pokoje.items():
        assert p['pomieszczenie']==f'2.0{i}' and p['rewizja']=='PD10'
        assert not y['osie'].keys() & p['punkty'].keys()
        y['osie'].update({k:v['xyz'] for k,v in p['punkty'].items()})
        y['meble'].update({k:[i,*v] for k,v in p['meble'].items()})
        y['wentylacja'].update(p['wentylacja'])
    return y,pokoje
