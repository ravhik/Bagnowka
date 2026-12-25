"""Eksport geometrii do Blendera oraz publikacja obejrzanych kadrów (--publikuj)."""
import argparse
import ast
import json
import shutil
from pathlib import Path

import pymupdf as pdf
from pralnia_funkcja import Pralnia, ROOM, ROOT

OUT = ROOT / 'Srodowisko/_build/W6/widoki'

DEST = ROOT / 'Srodowisko/_build/W6/kadry'        # W6 zastąpiona, w pokoju są tylko kadry W7
REW = 'W6'


def kadry():
    """Nazwy plików i ustawienia kamer wprost ze skryptu renderującego."""
    src = (Path(__file__).parent/'render_pralnia_w6.py').read_text('utf8')
    rows = next(ast.literal_eval(s.value) for s in ast.parse(src).body
                if isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', '') == 'KADRY')
    return {f'{REW}_{k}_{row[0]}.png': row for k, row in rows.items()}


def sprawdz_zestaw(src, width=1920):
    names = set(kadry())
    found = {f.name for f in src.glob(f'{REW}_*.png')}
    if found != names:
        raise ValueError(f'Niespójny zestaw kadrów: {sorted(found ^ names)}')
    for name in names:
        img = pdf.Pixmap(str(src/name))
        if max(img.width, img.height) != width or img.colorspace.n != 3:
            raise ValueError(f'Błędny format {name}')


def publikuj(width=1920):
    src = OUT/str(width)
    sprawdz_zestaw(src, width)
    if json.loads((OUT/'scena.json').read_text('utf8')) != json.loads(json.dumps(dane())):
        raise ValueError('Zmieniono układ od eksportu do Blendera')
    DEST.mkdir(parents=True, exist_ok=True)
    for old in DEST.glob(f'{REW}_*.png'):
        old.unlink()
    for name in sorted(kadry()):
        shutil.copyfile(src/name, DEST/name)
        print(DEST/name)


def dane():
    p = Pralnia()
    if err := p.errors():
        raise ValueError(err)
    def opening(obj):
        return dict(x0=obj['rect'][0], x1=obj['rect'][2], z1=obj['z'][1])
    def xy(point):
        return dict(zip(('x','y'),point['xy']))
    d = dict(XW=p.w, XW_G=p.w, XE=p.e, XE_G=p.e, YN=p.n, YN_G=p.n, YS=p.s, YS_G=p.s,
             H=p.height, OKNO=opening(p.window), DRZWI=opening(p.door), WENT=xy(p.vent),
             WPUST_WP1=xy(p.water['WP1']), PUNKTY_EL={k:dict(zip('xyz',v[2:5])) for k,v in p.points.items() if v[0]=='1.03'},
             meble={k:[*v.bounds, p.rows[k][6]] for k,v in p.shapes.items()},
             kosze=[(k,*v.bounds,h) for k,v,h in p.baskets],
             agd=[(k,*v.bounds,h) for k,v,h,_,_ in p.machines],
             technika={k:p.equipment[k]['box'] for k in ('CO02','RPral')}, din=p.din[0],
             wysuw=dict(droga=p.slides['wysuw'], prowadnica=list(map(int,p.slides['wym'].split('×')))),
             deska=p.ironing.bounds, f=p.f)
    return d


def eksport():
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'scena.json').write_text(json.dumps(dane(),ensure_ascii=False,indent=2),'utf8')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--publikuj', action='store_true')
    publikuj() if cli.parse_args().publikuj else eksport()
