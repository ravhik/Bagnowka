"""Kontrola korytarza 1.02 i przejść przy stole. Współrzędne w mm."""
import json
from functools import cached_property
from pathlib import Path

import yaml
from shapely import affinity
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

from bagnowka.budynek import Budynek
from bagnowka.model import Model
from bagnowka.scenariusze import Scenariusze, skrzydlo
from salon_model import zastosuj

ROOT = Path(__file__).resolve().parents[3]
ROOM = ROOT / '02_Kondygnacje/01_Parter/1.02_Komunikacja'
REQUIREMENTS = ROOT / 'Srodowisko/dane/wymagania.yaml'


class Komunikacja:
    def __init__(self):
        self.model = Model(wariant='F')
        zastosuj(self.model)
        self.building = Budynek(self.model)
        self.rooms = self.building.pomieszczenia
        room = yaml.safe_load((ROOM / 'pokoj.yaml').read_text('utf8'))
        self.cfg, self.floor_cfg = room['komunikacja'], room['posadzka']
        self.limits = yaml.safe_load(REQUIREMENTS.read_text('utf8'))['komunikacja_parteru']
        self.points = json.loads((ROOT / '01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']

    @cached_property
    def dining(self):
        return Scenariusze(self.model)

    @cached_property
    def day_floor(self):
        # Tolerancja styku wielokątów pokojowych wyznaczonych różnymi metodami.
        return unary_union([self.rooms[k].buffer(1) for k in ('1.02', '1.09', '1.10', '1.11')]).buffer(-1)

    @cached_property
    def day_obstacles(self):
        return unary_union(self.dining.baza + [shape for shape, _ in self.dining.hok]
                           + [box(*self.model.ar['schody']['rect'])])

    def arrangement(self, extension=0, dx=0, dy=0, seated=False, head=False, pullout_mm=None):
        """Stół i krzesła. Po rozłożeniu po cztery lub pięć krzeseł na długim boku."""
        x0, y0, x1, y1 = self.dining.stol.bounds
        table = box(x0 + dx, y0 + dy, x1 + extension + dx, y1 + dy)
        offset = 0 if not seated else self.cfg['wysuniecie_krzesla_mm'] if pullout_mm is None else pullout_mm
        if extension:
            count = self.cfg['stol_rozlozony']['miejsca_na_dlugim_boku'] if extension == 1400 else 4
            start = x0 + dx
            width = (x1 - x0 + extension) / count
            chairs = []
            for idx, sign in ((0, 1), (3, -1)):
                ref = self.dining.krz[idx]
                cx = ref.centroid.x
                chairs.extend(affinity.translate(ref, start + (i + .5) * width - cx, dy + sign * offset)
                              for i in range(count))
        else:
            chairs = [affinity.translate(g, dx, dy + (offset if i < 3 else -offset))
                      for i, g in enumerate(self.dining.krz)]
        if head:
            # Zajęte krzesło na krótkim boku, pełna obwiednia siedzącego.
            a, b, c, d = table.bounds
            y = (b + d) / 2
            chairs.append(box(c - 100, y - 270, c + 600, y + 270))
        return table, chairs

    def dining_space(self, table, chairs):
        return self.day_floor.difference(unary_union([self.day_obstacles, table, *chairs]))

    def dining_widths(self, table, chairs):
        space = self.dining_space(table, chairs)
        # Strefa dojścia przy ramce 120 mm i zasięgu 500 mm do obu skrajnych klawiszy.
        x, y = self.points['KL24'][2:4]
        reach = Point(x, y - 60).buffer(500).intersection(Point(x, y + 60).buffer(500))
        reach = reach.intersection(box(x + 150, y - 600, x + 600, y + 600))
        hall = Point(11100, -9230)
        # Celem tarasowym jest pole manewrowe przed skrzydłem HS O6.
        return (
            width(space, hall, box(10850, -13250, 11450, -12950)),
            width(space, hall, reach),
            width(space, hall, box(6120, -13000, 7160, -12720)),
        )

    @cached_property
    def layouts(self):
        setup = next(e['rozlozenie'] for e in self.model.wy if e['id'] == 'J-STOL')
        new = self.cfg['stol_rozlozony']
        return {
            'codzien': self.arrangement(seated=True),
            'baza': self.arrangement(setup['o'], setup['przesun'], seated=True, head=True),
            'propozycja': self.arrangement(setup['o'], new['przesun_x_mm'], new['przesun_y_mm'],
                                           seated=True, head=new['miejsce_u_szczytu']),
        }

    @cached_property
    def widths_by_layout(self):
        return {name: self.dining_widths(*shapes) for name, shapes in self.layouts.items()}

    @cached_property
    def hall_floor(self):
        return self.rooms['1.02']

    # Podłoga drewniana (P-315). Styki z sąsiednimi posadzkami leżą pod zamkniętymi skrzydłami drzwi.
    FLOOR_DOORS = {'D-1.03': 'N', 'D-1.04': 'N', 'D-1.05': 'E', 'D-1.07': 'S', 'D-WC': 'S'}

    @cached_property
    def door_joints(self):
        """{drzwi: (x0, y0, x1, y1)} — pas podłogi holu w ościeżu, do osi zamkniętego skrzydła."""
        x0, y0, x1, y1 = self.hall_floor.bounds
        north = {'D-1.03': min(p[1] for p in self.hall_floor.exterior.coords if y0 + 100 < p[1] < y1 - 100), 'D-1.04': y1}
        out = {}
        for name, side in self.FLOOR_DOORS.items():
            o = self.building.otwory[name]
            (hx, hy), w = o['skrzydlo']['zawias'], o['skrzydlo']['szer']
            if side == 'E':
                a = hy - w if hy > (o['rect'][1] + o['rect'][3]) / 2 else hy
                out[name] = (x1, a, hx + 22, a + w)
                continue
            a = hx - w if hx > (o['rect'][0] + o['rect'][2]) / 2 else hx
            # Skrzydło 44 mm leży po przeciwnej stronie zawiasu niż kierunek otwierania.
            axis = hy + 22 if o['skrzydlo'].get('kier') == 'S' else hy - 22
            out[name] = (a, north[name], a + w, axis) if side == 'N' else (a, axis, a + w, y0)
        return out

    @cached_property
    def wood_floor(self):
        """Pole deski: hol ze szczeliną przy ścianach, od połowy dylatacji portalu do osi skrzydeł."""
        gap, edge = self.floor_cfg['szczelina'], self.floor_cfg['granica_x']
        core = self.hall_floor.buffer(-gap, join_style='mitre')
        lap, end = gap + 5, gap / 2                    # zakład na pole holu; deska kończy się przed osią styku
        parts = [core, box(edge + gap / 2, core.bounds[1], edge + 2 * gap, self._north - gap)]
        for name, (a, b, c, d) in self.door_joints.items():
            parts.append({'E': box(a - lap, b + gap, c - end, d - gap), 'N': box(a + gap, b - lap, c - gap, d - end),
                          'S': box(a + gap, b + end, c - gap, d + lap)}[self.FLOOR_DOORS[name]])
        return unary_union(parts)

    @property
    def _north(self):
        """Lico ściany pralni, północna krawędź wąskiej części holu."""
        return self.door_joints['D-1.03'][1]

    @cached_property
    def boards(self):
        """[(rząd, wielokąt deski)]. Rzędy wzdłuż korytarza, styki czołowe przesunięte o co najmniej 600 mm."""
        (length, width), gap = self.floor_cfg['modul'], self.floor_cfg['szczelina']
        edge, y = self.floor_cfg['start'][0] + gap / 2, self.floor_cfg['start'][1]
        _, bottom, right, top = self.wood_floor.bounds
        lines = [y + self.floor_cfg['pierwszy_rzad'] - width]
        while lines[0] > bottom:
            lines.insert(0, lines[0] - width)
        while lines[-1] < top:
            lines.append(lines[-1] + width)
        out = []
        for i, (a, b) in enumerate(zip(lines, lines[1:])):
            xs = [edge - 1, edge + (600, 1300, 2000)[i % 3]]
            while xs[-1] < right:
                xs.append(xs[-1] + length)
            if a >= self._north - gap or b <= y:
                xs = [edge - 1, right + 1]            # wnęka i ościeża: rzędy krótsze od jednej deski
            for c, d in zip(xs, xs[1:]):
                g = self.wood_floor.intersection(box(c, a, d, b))
                out += [(i, q) for q in getattr(g, 'geoms', [g]) if q.area > 1]
        return out

    def board_edges(self):
        """Szerokości skrajnych rzędów: przy ścianie płd., przy ścianie pralni i przy drzwiach gabinetu."""
        gap, width = self.floor_cfg['szczelina'], self.floor_cfg['modul'][1]
        first, start = self.floor_cfg['pierwszy_rzad'], self.floor_cfg['start'][1]
        rest = lambda y: (y - gap - start - first) % width
        return tuple(round(v) for v in (first, rest(self._north), rest(self.hall_floor.bounds[3])))

    def leaf_wc(self, angle=90):
        door = self.building.otwory['D-WC']['skrzydlo']
        return skrzydlo(door['zawias'], door['szer'], 180 - angle, strona=-1)

    def leaf_wc_folded(self):
        """Skrzydło 45 mm odłożone na lico ściany holu."""
        door = self.building.otwory['D-WC']['skrzydlo']
        x, y = door['zawias'][0], self.hall_floor.bounds[1]
        return box(x, y, x + door['szer'], y + 45)

    def hall_widths(self):
        """Najwęższy przekrój prostopadły do osi w części SW10–SW19c."""
        x = self.building.otwory['D-WC']['skrzydlo']['zawias'][0]
        line = LineString([(x + 5, -10000), (x + 5, -8400)])
        clear = self.hall_floor.intersection(line)
        # Drzwi zamknięte, otwarte do 90° i odłożone na ścianę holu.
        return tuple(round(clear.difference(g).length) for g in (Point(), self.leaf_wc(), self.leaf_wc_folded()))

    def o5_width(self):
        door = yaml.safe_load((ROOM.parent / '1.09_Salon/S1/s1.yaml').read_text('utf8'))['drzwi_ru']
        x, y = door['zawias']
        table, chairs = self.layouts['propozycja']
        space = self.dining_space(table, chairs).difference(skrzydlo((x, y), door['szer'], 90, strona=-1))
        return width(space, Point(11100, -9230), box(x + 150, y + 100, x + 820, y + 650))

    def project_rows(self):
        """Rozdziela stan projektu od wyniku wariantu do akceptacji."""
        empty, swing, folded = self.hall_widths()
        daily = self.widths_by_layout['codzien']
        before = self.widths_by_layout['baza']
        after = self.widths_by_layout['propozycja']
        hall = self.limits['korytarz_mm']
        main = self.limits['glowna_droga_mm']
        tray = self.limits['droga_z_taca_mm']
        key = self.limits['dostep_do_kl24_mm']
        vals = [
            ('SC-04', '1.02', 'Hol przy WC, drzwi zamknięte', empty, hall, 'Szerokość w licach tynków'),
            ('SC-04a', '1.02', 'Hol podczas otwarcia D-WC do 90°', swing, main, f'Chwilowo, P-206; skrzydło na ścianie: {folded} mm'),
            ('SC-19', '1.10', 'Dojście do HS O6 przy zajętych krzesłach, stół 2000', daily[2], tray, 'Pole przed skrzydłem HS, bez światła ramy'),
            ('SC-19a', '1.10/1.09', 'Hol do salonu, stół 3400 z zajętym szczytem', before[0], main, f'K1 bez krzesła u szczytu — {after[0]} mm'),
            ('SC-19b', '1.10/1.09', 'Dojście do KL24 przy stole 3400 z zajętym szczytem', before[1], key, f'K1 — {after[1]} mm'),
            ('SC-19c', '1.10', 'Dojście do HS O6, stół 3400 z zajętym szczytem', before[2], tray, f'K1 — {after[2]} mm, przyjęto priorytet dojścia do salonu i KL24'),
        ]
        return [[n, p, title, result, goal, 'OK' if result >= goal else 'DO KOORDYNACJI', note]
                for n, p, title, result, goal, note in vals]


def width(space, start, end):
    """Dolne oszacowanie średnicy w mm. Koło ma przejść w jednym obszarze spójnym."""
    low, high = 0, 1801
    while high - low > 1:
        middle = (low + high) // 2
        inset = space.buffer(-middle / 2)
        areas = inset.geoms if inset.geom_type == 'MultiPolygon' else (inset,)
        if any(area.covers(start) and area.intersects(end) for area in areas):
            low = middle
        else:
            high = middle
    return low


def export_floor():
    """Układ desek i profile dla render_komunikacja.py, który działa w Pythonie Blendera."""
    k = Komunikacja()
    edge, half = k.floor_cfg['granica_x'], 12.5
    strips = [(edge - half, k.hall_floor.bounds[1], edge + half, k._north)]
    for name, (a, b, c, d) in k.door_joints.items():
        side = k.FLOOR_DOORS[name]
        y = d if side == 'N' else b
        strips.append((c - half, b, c + half, d) if side == 'E' else (a, y - half, c, y + half))
    path = ROOT / 'Srodowisko/_build/komunikacja/deski.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'deski': [[list(p) for p in g.simplify(.01).exterior.coords[:-1]] for _, g in k.boards], 'profile': strips}), 'utf8')
    print(path)


if __name__ == '__main__':
    export_floor()
