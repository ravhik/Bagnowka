"""Eksport geometrii do Blendera bez zależności od bibliotek w jego Pythonie."""
import json
from pralnia_funkcja import Pralnia, ROOT

OUT = ROOT / 'Srodowisko/_build/W5/widoki'


def eksport():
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
             deska=p.ironing.bounds, f=p.f)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'scena.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')


if __name__ == '__main__':
    eksport()
