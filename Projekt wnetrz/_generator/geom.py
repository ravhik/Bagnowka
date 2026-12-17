# -*- coding: utf-8 -*-
"""Geometria z podkładów K01/K02: drzwi (łuki skrzydeł A_Stolarka), okna (prostokąty ram w ścianach zewn.),
przypisanie do pomieszczeń (wieloboki PW IS ozc.json)."""
import math

import ezdxf
from shapely.geometry import Point

import src

DOOR_114 = (770.0, -9880.0, 1790.0, -9420.0)    # drzwi zewn. 1.14 zlikwidowane (rev2 U1.3)


def room_at(floor, x, y, polys=None):
    polys = polys or src.room_polys(floor)
    p = Point(x, y)
    best = None
    for k, P in polys.items():
        d = P.distance(p)
        if d < 1e-6:
            return k
        if d < 120 and (best is None or d < best[0]):
            best = (d, k)
    return best[1] if best else "zewn."


def doors(floor):
    msp = ezdxf.readfile(str(src.PODKLAD[floor])).modelspace()
    polys = src.room_polys(floor)
    out = []
    for e in msp.query("ARC"):
        if e.dxf.layer != "A_Stolarka":
            continue
        c, r = e.dxf.center, e.dxf.radius
        a0, a1 = math.radians(e.dxf.start_angle), math.radians(e.dxf.end_angle)
        # skrzydło otwarte = linia z zawiasu; skrzydło zamknięte = drugi koniec łuku
        leaf = None
        for l in msp.query("LINE"):
            if l.dxf.layer == "A_Stolarka" and math.dist((l.dxf.start.x, l.dxf.start.y), (c.x, c.y)) < 2:
                leaf = (l.dxf.end.x - c.x, l.dxf.end.y - c.y)
        ends = [(math.cos(a0), math.sin(a0)), (math.cos(a1), math.sin(a1))]
        if leaf:
            lu = (leaf[0] / r, leaf[1] / r)
            closed = max(ends, key=lambda u: math.dist(u, lu))
            openu = lu
        else:
            closed, openu = ends
        mid = (c.x + closed[0] * r / 2, c.y + closed[1] * r / 2)
        n = (-closed[1], closed[0])
        sw = 1 if (n[0] * openu[0] + n[1] * openu[1]) > 0 else -1
        side_open = room_at(floor, mid[0] + n[0] * sw * 400, mid[1] + n[1] * sw * 400, polys)
        side_other = room_at(floor, mid[0] - n[0] * sw * 400, mid[1] - n[1] * sw * 400, polys)
        removed = floor == 0 and DOOR_114[0] - 80 <= c.x <= DOOR_114[2] + 80 and -10600 <= c.y <= DOOR_114[3] + 120
        out.append(dict(hinge=(round(c.x), round(c.y)), w=round(r), mid=(round(mid[0]), round(mid[1])),
                        wall_dir="poz." if abs(closed[0]) > abs(closed[1]) else "pion.",
                        z=side_other, do=side_open, removed=removed))
    return out


def windows(floor):
    """Okna/przeszklenia: prostokątne ramy (grubość 80 mm) na A_Stolarka, łączone w ciągi."""
    msp = ezdxf.readfile(str(src.PODKLAD[floor])).modelspace()
    rects = []
    for e in msp.query("LWPOLYLINE"):
        if e.dxf.layer != "A_Stolarka" or not e.closed:
            continue
        pts = [(p[0], p[1]) for p in e.get_points()]
        if len(pts) != 4:
            continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        if max(w, h) >= 500 and min(w, h) <= 130:
            rects.append((min(xs), min(ys), max(xs), max(ys)))
    # łączenie przyległych ram w jedno przeszklenie
    rects.sort()
    groups = []
    for r in rects:
        for g in groups:
            horiz = (r[2] - r[0]) > (r[3] - r[1])
            gh = (g[2] - g[0]) > (g[3] - g[1])
            if horiz == gh and ((horiz and abs(r[1] - g[1]) < 5 and r[0] <= g[2] + 5 and r[2] >= g[0] - 5) or
                                (not horiz and abs(r[0] - g[0]) < 5 and r[1] <= g[3] + 5 and r[3] >= g[1] - 5)):
                g[0], g[1], g[2], g[3] = min(g[0], r[0]), min(g[1], r[1]), max(g[2], r[2]), max(g[3], r[3])
                g[4] += 1
                break
        else:
            groups.append([*r, 1])
    polys = src.room_polys(floor)
    out = []
    for x1, y1, x2, y2, n in groups:
        horiz = (x2 - x1) > (y2 - y1)
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        cand = [(cx, cy + 400), (cx, cy - 400)] if horiz else [(cx + 400, cy), (cx - 400, cy)]
        rooms = [room_at(floor, *p, polys) for p in cand]
        room = next((r for r in rooms if r != "zewn."), "zewn.")
        inside = cand[rooms.index(room)] if room in rooms else cand[0]
        orient = ("N" if inside[1] < cy else "S") if horiz else ("E" if inside[0] < cx else "W")
        out.append(dict(rect=(round(x1), round(y1), round(x2), round(y2)), w=round(max(x2 - x1, y2 - y1)),
                        room=room, orient=orient, parts=n, c=(round(cx), round(cy))))
    return out


if __name__ == "__main__":
    for fl in (0, 1):
        print("== drzwi", fl)
        for d in doors(fl):
            print("  ", d)
        print("== okna", fl)
        for w in windows(fl):
            print("  ", w)
