# -*- coding: utf-8 -*-
"""P-280: każde urządzenie RS-485 ma jeden moduł boneIO, adres zgodny z punktem, bez bramek GW."""
import json
import re
from pathlib import Path

import yaml

R = Path(__file__).resolve().parents[2]
czyt = lambda p: yaml.safe_load((R / p).read_text('utf8'))
T = czyt('01_Baza_Domu/instalacje/telemetria.yaml')
P = json.loads((R / '01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
PODD = {k: v for f in (R / '02_Kondygnacje/02_Poddasze').glob('2.0*/pokoj.yaml') for k, v in yaml.safe_load(f.read_text('utf8'))['punkty'].items()}


def test_jeden_modul_i_limit():
    u = [k for m in T['rs485'].values() for k in m]
    assert len(u) == len(set(u))
    assert all(len(m) <= T['max_urzadzen_na_modul'] for m in T['rs485'].values())
    moduly = {r['modul'] for r in czyt('01_Baza_Domu/instalacje/elektryka_sh.yaml')['smarthome_pt02']}
    assert all(m in moduly for m in T['rs485'] if not m.startswith('RP1'))
    assert not moduly & set(T['usuniete'])


def test_dlugosc_magistrali():
    """P-282: przelotowo, każdy kabel poza ostatnim liczony tam i z powrotem."""
    for m, u in T['rs485'].items():
        d = [T['dlugosci_m'][k] for k, v in u.items() if v[0] != 'w szafie']
        assert not d or 2 * sum(d) - max(d) <= T['max_magistrala_m'], (m, d)


def test_punkty_zgodne():
    for m, urz in T['rs485'].items():
        for k in urz:
            ster = P[k][5] if k in P else PODD[k]['ster'] if k in PODD else None
            assert ster is None and k in ('LM01', 'WS01') or f'{m} RS-485' in ster, (k, m, ster)


def test_bez_bramek():
    for k, s in [(k, v[5]) for k, v in P.items()] + [(k, v.get('ster')) for k, v in PODD.items()]:
        assert not re.search(r'\bGW-', str(s)), (k, s)
