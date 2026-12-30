"""Arkusz A1 komunikacji K1. DXF do konwersji PDF i DWG przez CADCraft."""
from types import SimpleNamespace

import yaml
from shapely.geometry import LineString, Point, box

from bagnowka.cad import Rys
from kontrola_rysunkow import sprawdz
from komunikacja import Komunikacja, ROOT

NR = 'F-1.02-01'
SC = 25
OUT = ROOT / 'Srodowisko/_build/komunikacja'
WALL = (224, 222, 216)
MEBLE = (230, 218, 198)
SLIDE = (187, 220, 209)
SWING = (245, 212, 200)
DESKA = (238, 220, 192)
JASTRYCH = (226, 226, 222)


def fill(r, shape, rgb, layer):
    if not shape.is_empty:
        r.wypelnij(shape, rgb)
        r.wielokat(shape, layer)


def walls(r, k, clip):
    for wall in k.building.sciany.values():
        if wall['kond'] != 0:
            continue
        for rect in wall.get('rdzen', []):
            part = box(*rect).intersection(clip)
            if part.area > 1:
                fill(r, part, WALL, 'A-SCIANA-PRZEKROJ')
                r.kreskuj(part, wall['mat'][0], SC)


def floors(r, k):
    """Podział posadzek: gres P1 do portalu, panele P3 w holu, profile w portalu i pod skrzydłami (P-316)."""
    edge = k.floor_cfg['granica_x']
    grid = yaml.safe_load((ROOT / 'Srodowisko/dane/architektura.yaml').read_text('utf8'))['posadzki']['P1']
    (w, h), (sx, sy), joint = grid['modul'], grid['start'], 2
    tiles = k.rooms['1.10'].difference(box(*k.model.ar['schody']['rect']))
    for i in range(10):
        r_line(r, tiles, (sx + i * (w + joint), -14000, sx + i * (w + joint), -8000))
        r_line(r, tiles, (5000, sy + i * (h + joint), edge, sy + i * (h + joint)))
    for _, board in k.boards:
        fill(r, board, DESKA, 'A-POSADZKA')
    r.linia((edge, k.hall_floor.bounds[1]), (edge, k._north), 'A-POSADZKA-GR', lineweight=50)
    for name, (a, b, c, d) in k.door_joints.items():
        side = k.FLOOR_DOORS[name]
        ends = {'E': ((c, b), (c, d)), 'N': ((a, d), (c, d)), 'S': ((a, b), (c, b))}[side]
        r.linia(*ends, 'A-POSADZKA-GR', lineweight=50)


def r_line(r, area, coords):
    cut = area.intersection(LineString([coords[:2], coords[2:]]))
    for part in getattr(cut, 'geoms', [cut]):
        if part.geom_type == 'LineString' and part.length > 1:
            r.linia(part.coords[0], part.coords[-1], 'A-POSADZKA')


def joint_detail(r, k):
    """Przekrój przez portal x = 11525 w osi holu; położenie rur z modelu podłogówki."""
    import podlogowka_dom
    dx, dy, sc = -k.floor_cfg['granica_x'], 9000, 5
    y = -9210
    x0, x1 = -230, 230
    rect = lambda a, b, c, d: box(a, b + dy, c, d + dy)
    fill(r, rect(x0, -130, x1, -90), WALL, 'A-KONTUR')
    r.kreskuj(rect(x0, -130, x1, -90), 'EPS', sc)
    for a, b in ((x0, -5), (5, x1)):
        fill(r, rect(a, -90, b, -20), JASTRYCH, 'A-KONTUR')
    fill(r, rect(-5, -90, 5, -14), SLIDE, 'A-KONTUR')
    fill(r, rect(x0, -20, -5, -10), (205, 205, 200), 'A-KONTUR')
    fill(r, rect(x0, -10, -5, 0), (218, 208, 194), 'A-KONTUR')
    fill(r, rect(5, -20, x1, -12), (205, 205, 200), 'A-KONTUR')
    fill(r, rect(5, -12, x1, -10), SWING, 'A-KONTUR')
    fill(r, rect(5, -10, x1, 0), DESKA, 'A-KONTUR')
    fill(r, rect(-12.5, 0, 12.5, 2), (120, 120, 120), 'A-KONTUR')
    fill(r, rect(-1, -12, 1, 0), (120, 120, 120), 'A-KONTUR')
    line = LineString([(k.floor_cfg['granica_x'] + x0, y), (k.floor_cfg['granica_x'] + x1, y)])
    for pipe in podlogowka_dom.rury().values():
        hit = pipe.intersection(line)
        for p in getattr(hit, 'geoms', [hit]):
            if p.geom_type == 'Point' and abs(p.x + dx) < x1 - 10:
                for rad in (8, 6):
                    r.m.add_circle((p.x + dx, dy - 80), rad, dxfattribs={'layer': 'S-CO-ZAS'})
    for p, q, t in (((-215, -5), (-205, 75), 'P1 gres 10'), ((-195, -15), (-185, 52), 'klej i wyrównanie 10'),
                    ((0, 1), (5, 100), 'profil T 25, stal szczotkowana'), ((50, -7), (60, 75), 'P3 panel 10'),
                    ((35, -16), (45, 52), 'mata 2, wyrównanie 8')):
        r.odnosnik((p[0], p[1] + dy), (q[0], q[1] + dy), t, sc, h=2)
    r.tekst('JASTRYCH', (-150, dy - 45), 2, sc)
    r.tekst('JASTRYCH', (120, dy - 45), 2, sc)
    r.tekst('EPS', (0, dy - 110), 2, sc, tlo=True)
    r.wymiary([-5, 5], dy - 155, sc, 'x', dy - 130, 'mm')
    r.tekst('dylatacja', (45, dy - 155), 2, sc, al='L')
    r.tekst('±0,00', (222, dy + 14), 2, sc, al='R')


def doors(r, k):
    angles = {'E': (0, 270), 'N': (90, 180), 'S': (180, 270), 'W': (180, 270)}
    for symbol in ('Dz1', 'D-1.15a', 'D-1.03', 'D-1.04', 'D-1.05', 'D-1.07', 'D-WC'):
        opening = k.building.otwory[symbol]
        r.wielokat(box(*opening['rect']), 'A-STOLARKA')
        s = opening['skrzydlo']
        x, y = s['zawias']
        w = s['szer']
        if symbol == 'D-WC':
            fill(r, k.leaf_wc(), SWING, 'A-OTWIERANIE')
            fill(r, k.leaf_wc_folded(), SLIDE, 'A-STOLARKA')
            a0, a1 = 0, 180
        else:
            d = s['kier']
            a0, a1 = angles[d]
            if d in ('N', 'S'):
                other = opening['rect'][2] if x < sum(opening['rect'][::2]) / 2 else opening['rect'][0]
                a0, a1 = ((0, 90) if other > x else (90, 180)) if d == 'N' else ((270, 360) if other > x else (180, 270))
            elif d == 'E':
                a0, a1 = 270, 360
            tip = {'N': (x, y + w), 'S': (x, y - w), 'E': (x + w, y), 'W': (x - w, y)}[d]
            r.linia((x, y), tip, 'A-STOLARKA')
        r.m.add_arc((x, y), w, a0, a1, dxfattribs={'layer': 'A-OTWIERANIE'})


def point_overlay(r, k):
    layers = {'L': 'O-OPRAWA', 'G': 'E-GNIAZDO', 'K': 'E-STEROWANIE', 'H': 'T-AUTOMATYKA'}
    offsets = {'DET07': (0, -180), 'AP02': (0, 130), 'PIR02': (230, 0), 'K4c': (170, 130), 'K4d': (170, 130), 'PR28': (-40, 160),
               'K4b': (0, 130), 'KL24': (220, -60), 'GN60': (220, 25),
               'TS02': (-160, -140), 'PR2': (75, 120), 'KN-P2': (290, -90)}
    for key, entry in k.points.items():
        room, group, x, y, z = entry[:5]
        if room != '1.02' and key not in ('KL24', 'KL9'):
            continue
        layer = layers.get(group, 'T-SSWIN' if key.startswith(('DET', 'PIR')) else 'T-AUTOMATYKA')
        r.m.add_circle((x, y), 35, dxfattribs={'layer': layer})
        dx, dy = offsets.get(key, (0, 120))
        r.tekst(key, (x + dx, y + dy), 1.8, SC, w=layer, tlo=True, rejestruj=False)


def plan(r, k):
    clip = box(5800, -13500, 15750, -4500)
    floors(r, k)
    walls(r, k, clip)
    fill(r, box(*k.model.ar['schody']['rect']), MEBLE, 'A-NAD')
    r.wielokat(k.day_obstacles.intersection(box(5990, -13400, 11200, -9590)), 'W-MEBLE')
    for name in ('O6',):
        fill(r, box(*k.building.otwory[name]['rect']), SLIDE, 'A-STOLARKA')
    table, chairs = k.layouts['propozycja']
    fill(r, table, MEBLE, 'W-MEBLE')
    for chair in chairs:
        fill(r, chair, MEBLE, 'W-MEBLE')
    r.wielokat(k.layouts['codzien'][0], 'A-NAD')
    r.tekst('STÓŁ 3400 · 5 + 5', table.centroid.coords[0], 2.2, SC, gr=True)
    doors(r, k)
    # E06 i E13 zgodnie z zatwierdzonym rzutem wiatrołapu w cad_pokoje.py (P-334: E06 zlicowane ze ścianą od holu Y=-8574).
    for left, right in ((9900, 9932), (10511, 10543), (11493, 11525)):
        fill(r, box(left, -8574, right, -8524), WALL, 'A-STOLARKA')
    r.linia((9932, -8554), (10511, -8554), 'A-STOLARKA', lineweight=35)
    r.linia((11493, -8524), (11493, -7574), 'A-STOLARKA')
    r.m.add_arc((11493, -8524), 950, 90, 180, dxfattribs={'layer': 'A-OTWIERANIE'})
    r.wielokat(box(7260, -6445, 8290, -6405), 'A-STOLARKA')
    fill(r, box(11260, -6015, 11495, -4915), MEBLE, 'W-MEBLE')
    r.wielokat(Point(11030, -5625).buffer(220), 'W-MEBLE')
    r.tekst('E06 loft 1625', (10670, -8415), 2, SC, tlo=True)
    for label, pos in [('1.01 Wiatrołap', (10430,-6550)), ('Garaż', (8290,-6200)),
                       ('1.02 Hol', (12000,-8800)), ('1.08 WC', (12900,-10350)),
                       ('1.03 Pralnia', (12950,-7810)), ('1.04 Gabinet', (14770,-7250)),
                       ('1.07 Sypialnia', (14790,-10280)), ('1.05 Łazienka', (15340,-7910)),
                       ('O6 HS', (6500,-13282)), ('1.09 Salon S1', (11250,-13340)),
                       ('1.11 Kuchnia', (6450,-10350)), ('Schody / ZS', (8440,-9010))]:
        r.tekst(label, pos, 2.05, SC, gr=True, tlo=True, rejestruj=False)
    b = yaml.safe_load((ROOT / '01_Baza_Domu/budynek.yaml').read_text('utf8'))['belki']['Poz-0.2']['rect']
    r.wielokat(box(*b), 'A-NAD')
    r.tekst('Poz-0.2 (+2,75) ukryty w GK +2,70', ((b[0] + b[2]) / 2, -9220), 1.8, SC, w='A-NAD', rot=90, tlo=True, rejestruj=False)
    r.linia((11525, -9885), (11525, -8574), 'A-NAD', linetype='KRESKOWA', lineweight=25)
    r.tekst('SUFIT GK +2,70 →', (11610, -9770), 1.8, SC, w='A-NAD', al='L', tlo=True, rejestruj=False)
    r.tekst('P1 GRES 120 × 60', (10700, -9640), 1.8, SC, w='A-POSADZKA-GR', tlo=True, rejestruj=False)
    r.tekst('P3 PANELE DĄB', (13120, -9500), 1.8, SC, w='A-POSADZKA-GR', tlo=True, rejestruj=False)
    point_overlay(r, k)
    r.wymiary([-9884.5, -8573.5], 11670, SC, 'y', 11710, 'mm')
    r.wymiary([table.bounds[0], table.bounds[2]], -12085, SC, 'x', table.bounds[1], 'mm')
    r.wymiary([table.bounds[1], table.bounds[3]], 10400, SC, 'y', table.bounds[2], 'mm')


def door_detail(r, k):
    """Rozwinięcie ściany południowej od strony holu, odsunięte od rzutu."""
    dx, dy = -11900, 5000

    def rect(x0, z0, x1, z1):
        return box(x0 + dx, z0 + dy, x1 + dx, z1 + dy)

    opening = k.building.otwory['D-WC']['rect']
    bedroom = k.building.otwory['D-1.07']['rect']
    x0, _, x1, _ = k.leaf_wc_folded().bounds
    wall = rect(11675, 0, 15465, 2800).difference(
        rect(opening[0], 0, opening[2], 2080).union(rect(bedroom[0], 0, bedroom[2], 2080)))
    fill(r, wall, WALL, 'A-SCIANA-PRZEKROJ')
    fill(r, rect(x0, 10, x1, 2060), SLIDE, 'A-STOLARKA')
    r.linia((11675 + dx, dy + 2700), (15465 + dx, dy + 2700), 'A-NAD', linetype='KRESKOWA', lineweight=25)
    r.tekst('SUFIT PODWIESZANY GK +2,70 (KRYJE Poz-0.2 +2,75)', (13570 + dx, dy + 2750), 1.8, SC, w='A-NAD')
    r.tekst('D-WC', (12890 + dx, dy + 850), 2.3, SC)
    r.tekst('SKRZYDŁO 180°', (13710 + dx, dy + 850), 2, SC)
    r.tekst('D-1.07', (14810 + dx, dy + 850), 2.3, SC)
    r.tekst('±0,00 P3', (11720 + dx, dy - 145), 2, SC, al='L')
    r.wymiary([opening[0] + dx, opening[2] + dx], dy + 2270, SC, 'x', dy + 2080, 'mm')
    r.wymiary([opening[2] + dx, x1 + dx, bedroom[0] + dx], dy + 2280, SC, 'x', dy + 2080, 'mm')
    r.wymiary([dy, dy + 2080, dy + 2700, dy + 2800], 15350 + dx, SC, 'y', 15280 + dx, 'mm')


def main():
    k = Komunikacja()
    k.model.pr['projekt'].update(rewizja=k.cfg['rewizja'], data='2026-12-28')
    r = Rys('A1', NR, 'Parter · komunikacja 1.02 i przejścia przy stole',
            'K1  /  Rzut porównawczy, rozwinięcie ściany WC i sprawdzenie przejść',
            'Wnętrza / funkcja', '1:25', SimpleNamespace(pr=k.model.pr),
            stadium='Koncepcja funkcjonalna — do uzgodnień')
    plan(r, k)
    door_detail(r, k)
    joint_detail(r, k)
    r.rzutnia(27, 122, 401, 371, (10775, -9000), SC)
    r.rzutnia(446, 348, 182, 135, (1700, 6320), SC)
    r.rzutnia(640, 400, 185, 92, (0, 8965), 5)
    r.pt('RZUT / STÓŁ 3400 W USTAWIENIU K1', 27, 505, 3.2, gr=True)
    r.pt('PORTAL HOLU, STYK GRES / PANELE 1:5', 641, 505, 3.2, gr=True)
    r.pt('SW19c / SW17 OD STRONY HOLU', 447, 505, 3.2, gr=True)
    r.polnoc(414, 510, r=5)
    r.podzialka(30, 106, SC)
    a, b, c = k.hall_widths()
    daily, base, proposal = (k.widths_by_layout[name] for name in ('codzien', 'baza', 'propozycja'))
    r.tabela(447, 335, [('Scenariusz, minimalny prześwit', 172), ('2000', 37), ('3400 baza', 42), ('3400 K1', 42)],
             [(n, daily[i], base[i], proposal[i]) for i, n in enumerate(
                 ('Hol → salon', 'Hol → klawisze KL24', 'Hol → pole przed HSem O6'))], h=2.3, pad=2,
             tytul='Jadalnia · zajęte miejsca · mm')
    r.tabela(447, 267, [('Przekrój przy WC', 192), ('Prześwit [mm]', 79)],
             [('W licach tynków, bez przeszkód', a), ('Skrzydło rozwierne 90°', b), ('Skrzydło odłożone na ścianę, 180°', c)],
             h=2.3, pad=2, tytul='Hol · warunki przy otwieraniu')
    y = r.pakapit('K1 · przy 3400 mm stół przestawić o 400 mm w lewo i 210 mm w stronę schodów względem ustawienia codziennego. Pięć miejsc po każdej długiej stronie, bez miejsc u szczytu.', 447, 204, 338, 2.6)
    y = r.pakapit('D-WC · zwykłe drzwi rozwierne do holu, decyzja inwestora z 25.12.2026. Zawiasy o kącie 180° po stronie sypialni, odbój na ścianie. Zamek z awaryjnym otwieraniem od holu, podcięcie 14 mm na przepływ powietrza (P-329). Przy skrzydle 90° hol jest chwilowo zwężony.', 447, y - 10, 338, 2.6)
    y = r.pakapit('Rozmieszczenie punktów instalacyjnych według aktualnej bazy. Zestawienie przejść dotyczy aranżacji z wysunięciem krzesła 120 mm.', 447, y - 10, 338, 2.6)
    first, last = k.board_edges()
    area = k.wood_floor.area / 1e6
    r.tabela(447, y - 8, [('Podłoga z paneli', 52), ('Ustalenie', 326)], [
        ('Zakres', f'Cały hol 1.02 od portalu x = {k.floor_cfg["granica_x"]} do osi skrzydeł pięciu drzwi, ' + f'{area:.2f}'.replace('.', ',') + ' m²; zamówić z zapasem 10 %.'),
        ('Panel', 'P3, laminowany dąb AC5 10 mm, ten sam wyrób i kolor co w 1.04, 1.06 i 1.07. Pływająco na macie dopuszczonej na ogrzewanie podłogowe. Wersja odporna na wodę, bo hol obsługuje pralnię i WC.'),
        ('Układ', f'Panele 1380 × 190 w poprzek korytarza, dłuższą krawędzią do płytek. Przy płytkach pełny panel {first} mm, przy ścianie łazienki {last} mm. W wąskiej części holu, poza drzwiami, bez styków czołowych.'),
        ('Styki', 'Profil w portalu na dylatacji jastrychu i pod zamkniętymi skrzydłami drzwi, wszystkie posadzki na ±0,00, bez progów. Profil kleić tylko po stronie gresu. Przy pralni, WC i łazience styk uszczelnić elastycznie.'),
        ('Ściany', 'Szczelina 10 mm pod cokołem. Paneli nie kleić do podłoża ani do profili. Wilgotność jastrychu według karty wyrobu, po wygrzaniu.')], h=2.3, pad=1.2, tytul='Posadzka · P-316')
    r.pakapit('Skrzydło drzwi WC otwarte do 90° zaznaczono na różowo, odłożone na ścianę holu na zielono. Stół 2000 pokazano cienkim obrysem. Wymiary w mm. Źródła i ograniczenia podano w raporcie K1.', 28, 91, 359, 2.5)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f'{NR}.dxf'
    r.d.saveas(path)
    problems, _, _ = sprawdz(path)
    if problems:
        raise SystemExit(problems)
    print(path)


if __name__ == '__main__':
    main()
