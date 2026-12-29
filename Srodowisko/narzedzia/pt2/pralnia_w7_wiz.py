"""Eksport sceny W7 do Blendera i kopiowanie obejrzanych arkuszy oraz kadrów do 01_funkcja i 02_wnetrze pralni (--publikuj).
W7 jest wersją obowiązującą od 2026-12-21; usuwa tylko poprzednie pliki W7, nie rusza archiwum W6."""
import argparse
import json
import shutil

import pralnia_wiz
from pralnia_funkcja import ROOT
from pralnia_funkcja import ROOM
from pralnia_w7 import PralniaW7

OUT = ROOT/'Srodowisko/_build/W7'


def dane():
    p = PralniaW7()
    if err := p.errors():
        raise ValueError(err)
    d = pralnia_wiz.dane()          # powłoka, punkty, szafa RPral i CO02 z W6
    a = p.agd
    for k in ('GN3', 'GN4', 'GN5', 'GN6'):
        d['PUNKTY_EL'][k] = dict(zip('xyz', p.c['punkty'][k]))
    # osprzęt przy wejściu wg bazy punktów (P-281: TS03 i TH01 w ramce KL-1.03); LED w pralni usunięte (P-284)
    baza = json.loads((ROOT/'01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
    for k in ('KL-1.03', 'TS03', 'TH01', 'CZ1'):
        d['PUNKTY_EL'][k] = dict(zip('xyz', baza[k][2:5]))
    d['PUNKTY_EL'].pop('Pr-LED', None)
    d['technika']['CO02'] = list(p.co02)
    d['meble'] = {'R-TECH': d['meble']['R-TECH']}
    d.update(stale={k: list(b) for k, b in p.stale.items()}, cfg=p.c, deska_otwarta=list(p.deska_otwarta),
             slupek=[(k, *v['box'][:2], *v['box'][3:5], v['h'], v['box'][2]) for k, v in a.items()],
             suszarki=[dict(z=s['z'], y=list(s['y'])) for s in p.suszarki],
             kosze=[(n, b[0], b[1], b[3], b[4], b[5]) for n, b, _ in p.kosze])
    return d


def eksport():
    (OUT/'widoki').mkdir(exist_ok=True, parents=True)
    (OUT/'widoki/scena.json').write_text(json.dumps(dane(), ensure_ascii=False, indent=2), 'utf8')


def publikuj(width=1920):
    from cad_pralnia_w7 import NAZWY
    if json.loads((OUT/'widoki/scena.json').read_text('utf8')) != json.loads(json.dumps(dane())):
        raise ValueError('Zmieniono układ od eksportu do Blendera')
    kadry = sorted((OUT/'widoki'/str(width)).glob('W7_*.png'))
    if len(kadry) != 10:
        raise ValueError(f'Oczekiwano 10 kadrów, jest {len(kadry)}')
    for stary in [*(ROOM/'01_funkcja').glob('F-1.03_*_W7_*'), *(ROOM/'02_wnetrze').glob('W7_*.png')]:
        stary.unlink()
    for nr, nazwa in NAZWY.items():
        for ext in ('.dwg', '.pdf'):
            if (OUT/(nr+ext)).stat().st_mtime < (OUT/(nr+'.dxf')).stat().st_mtime:
                raise ValueError(f'{nr}{ext} starszy niż DXF')
            shutil.copyfile(OUT/(nr+ext), ROOM/'01_funkcja'/(nazwa+ext))
    for f in kadry:
        shutil.copyfile(f, ROOM/'02_wnetrze'/f.name)
        print(f.name)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--publikuj', action='store_true')
    publikuj() if cli.parse_args().publikuj else eksport()
