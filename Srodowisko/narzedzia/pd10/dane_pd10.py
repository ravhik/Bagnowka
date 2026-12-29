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
    y['technika'] = {k: v['box'] for k, v in baza['instalacje']['urzadzenia'].items() if v['kond']==1 and 'box' in v and v['box'][5]>3230}   # P-326: rozdzielacze Flat 51 leżą pod posadzką, klapy sprawdza technika_t2
    y['kanaly'] = {}                                # P-324: okap bez kanału
    y['sufity_lokalne'][7] = [0, 0, 0, 0, 9999]     # P-251: pole pod dawny wywiew W-2.07 (H 1640 przy drzwiach) zbędne, zawór jest w ścianie-szafie (P-252)
    y['slup'] = baza['dach']['slupki']['Sd-2'][2]
    y['szyny_sala'] = {'Si1a': [12830, -16650, -11250, 7], 'Si1b': [14050, -16650, -13200, 5]}   # 2.06: jeden długi ciąg od drzwi + równoległy nad ciężarami przy lustrze
    y['gra']['tyl_biezni'] = [12200.0, -15120.0, 13530.0, -13120.0]                                # 2.06: pełne pole STOP 1330 × 2000 za bieżnią T01 (EN ISO 20957-6)
    y['gra']['gryf_z_obsluga'] = [13750, -14400, 15500, -13800]                                    # 2.06: otwarta strefa ćwiczeń przed lustrem i ATX
    y['tryby'] = {k: {mk: mv for mk, mv in v.items() if mk not in ('T05', 'T08', 'T12')} for k, v in y['tryby'].items()}  # T05 na stałe ze swobodnym dostępem, T12 na macie przy ATX
    from pokoj_204 import PALETA
    from pokoj_202 import PALETA as PALETA2
    from pokoj_205 import PALETA as PALETA5
    y['paleta'].update(PALETA)
    y['paleta'].update(PALETA2)
    from hol_201 import PALETA as PALETA1
    y['paleta'].update(PALETA1)
    from lazienka_203 import PALETA as PALETA3
    y['paleta'].update(PALETA3)
    y['paleta'].update(PALETA5)
    for i, p in pokoje.items():
        assert p['pomieszczenie']==f'2.0{i}' and p['rewizja']=='PD10'
        assert not y['osie'].keys() & p['punkty'].keys()
        y['osie'].update({k:v['xyz'] for k,v in p['punkty'].items()})
        y['meble'].update({k:[i,*v] for k,v in p['meble'].items()})
        y['wentylacja'].update(p['wentylacja'])
    return y,pokoje
