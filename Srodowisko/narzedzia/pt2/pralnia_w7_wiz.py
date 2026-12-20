"""Eksport sceny W7 do Blendera i kopiowanie obejrzanych arkuszy oraz kadrów do katalogu rewizji (--publikuj)."""
import argparse
import json
import shutil

import pralnia_wiz
from pralnia_funkcja import ROOT
from pralnia_w7 import W7, PralniaW7

OUT = ROOT/'Srodowisko/_build/W7'


def dane():
    p = PralniaW7()
    if err := p.errors():
        raise ValueError(err)
    d = pralnia_wiz.dane()          # powłoka, punkty, szafa RPral i CO02 z W6
    a = p.agd
    d['PUNKTY_EL']['GN6'] = dict(zip('xyz', p.c['deska']['gn6']))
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
    for nr, nazwa in NAZWY.items():
        for ext in ('.dwg', '.pdf'):
            if (OUT/(nr+ext)).stat().st_mtime < (OUT/(nr+'.dxf')).stat().st_mtime:
                raise ValueError(f'{nr}{ext} starszy niż DXF')
            shutil.copyfile(OUT/(nr+ext), W7/'01_funkcja'/(nazwa+ext))
    for f in sorted((OUT/'widoki'/str(width)).glob('W7_*.png')):
        shutil.copyfile(f, W7/'02_wnetrze'/f.name)
        print(f.name)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--publikuj', action='store_true')
    publikuj() if cli.parse_args().publikuj else eksport()
