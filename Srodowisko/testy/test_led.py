# -*- coding: utf-8 -*-
"""P-284: każda taśma LED ma zasilacz z miejscem i dostępem, usunięte nie wracają, zasilacz najwyżej w 80 %."""
import json
import re
from collections import defaultdict
from pathlib import Path

import yaml

R = Path(__file__).resolve().parents[2]
czyt = lambda p: yaml.safe_load(p.read_text('utf8'))
L = czyt(R / '01_Baza_Domu/instalacje/led.yaml')
P = {k: dict(pok=v[0], gr=v[1], ster=str(v[5]), obw=v[6], opis=v[8]) for k, v in json.loads((R / '01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty'].items()}
for f in (R / '02_Kondygnacje/02_Poddasze').glob('2.0*/pokoj.yaml'):
    y = czyt(f)
    P |= {k: dict(pok=str(f.parent.name[:4]), gr=v['grupa'], ster=str(v.get('ster')), obw=v['obwod'], opis=v['funkcja']) for k, v in y['punkty'].items()}
T, Z = L['taśmy'], L['zasilacze']
TASMA = re.compile(r'profil|taśm|\bLED\b.*(24 V|zasilacz)|zasilacz 24 V|zasilacz 30 W|LED w|LED pod|LED nocny|LED nad|LED wnętrza', re.I)
OPRAWA = re.compile(r'natynkow|downlight|sufitowa', re.I)


def brakujace(P, T):
    """Punkty wyglądające na taśmę, których nie ma na liście."""
    return [k for k, v in P.items() if v['gr'] in ('L', 'LED') and (TASMA.search(v['opis']) or 'PWM' in v['ster']) and not OPRAWA.search(v['opis'])
            and k not in T and k not in L['bez_taśmy'] and k not in ('GN86',)]


def obciazenia(T, Z):
    s = defaultdict(float)
    for v in T.values():
        s[v['zasilacz']] += v['W']
    return {k: s[k] / z['W'] for k, z in Z.items()}


def test_lista_pelna():
    assert not brakujace(P, T)
    assert brakujace(P, {k: v for k, v in T.items() if k != 'S5'}) == ['S5']
    assert set(T) <= set(P), set(T) - set(P)
    assert set(L['bez_taśmy']) <= set(P)


def test_usuniete_nie_wracaja():
    assert not set(L['usuniete']) & set(P)


def test_zasilacze():
    ob = obciazenia(T, Z)
    assert set(v['zasilacz'] for v in T.values()) == set(Z)
    assert all(0 < q <= L['obciazenie_max'] for q in ob.values()), ob
    assert all(z['miejsce'] and z['dostep'] for z in Z.values())
    assert max(obciazenia(T, Z | {'LZ-S': dict(W=100)}).values()) > L['obciazenie_max']


def test_zgodnosc_z_punktami():
    for k, v in T.items():
        p = P[k]
        z = Z[v['zasilacz']]
        assert p['obw'] == z['obwod'], (k, p['obw'], z['obwod'])
        if v['sciemniany']:
            assert 'PWM' in p['ster'], (k, p['ster'])
        if not v['zasilacz'].startswith('LZ'):
            assert p['pok'] == z['pokoj'], k
