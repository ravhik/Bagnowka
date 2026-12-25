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
        self.cfg = yaml.safe_load((ROOM / 'pokoj.yaml').read_text('utf8'))['komunikacja']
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
