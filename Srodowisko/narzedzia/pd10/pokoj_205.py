"""Wyposażenie pokoju dziecka 3 (2.05) w ciepłej beżowej palecie, spójnej ze wzorcem 2.04:
kolory, oprawione grafiki nad łóżkiem, dekoracje na dębowej półce nad biurkiem i drewniane klocki na dywanie.
Mm, osie budynku, h od posadzki."""
import math
import numpy as np
from bagnowka.ksztalt import Czesc, pudlo, walec, walec_x, walec_y, rura, toczony, poducha, rotm

PALETA = dict(
    akcent5='b8a690',       # ciepły piaskowy beż (dywan, narzuta, klosz lampki biurkowej, podkładka)
    tapicer5='c4b49e',      # miękki ciepły beż bouclé/welur (panele tapicerowane M10/M11 przy łóżku)
    bez_c='8d775f',         # głęboki karmelowy/kawowy beż (poducha M12 przy oknie, poduszka, narzuta)
    bez_j='dfd5c7',         # jasny owsiany beż (kołdra, poduszki, pudełka, tła grafik)
    krem_5='f3ede4',        # ciepły kremowy len (abażur lampki nocnej, książki, ramki)
    fronty5='f2f0ec',       # ciepły biały mat (fronty szafy M02, szuflad biurka M04, szafki M07)
    front_j5='ece8e1',      # jasny kremowo-biały korpus wnętrza szafy M02
    dab_j5='cdae86',        # jasny dąb zgodny z podłogą (rama łóżka, blat biurka, półka)
    fotel5='a99a87',        # ciepły beżowo-taupe fotel obrotowy M08
    uchwyt_5='26292c',      # czarny mat na uchwytach (spójny ze wzorcem 2.04)
    terak_5='b58062',       # ciepła naturalna terakota/ochra (drobne akcenty w zabawkach i książkach)
    oliwka_5='7f8e76',      # zgaszona szałwia/oliwka (mała roślinka na półce i akcenty)
)


def razem(cc, nazwa='dek205'):
    """Scala części po materiale w jedną siatkę dla szybkiego renderu."""
    w = {}
    for c in cc:
        w.setdefault(c.mat, []).append(c)
    out = []
    for m, q in w.items():
        V, F, n = [], [], 0
        for c in q:
            V.append(c.V)
            F.append(c.F + n)
            n += len(c.V)
        out.append(Czesc(np.vstack(V), np.vstack(F), m, nazwa))
    return out


def grafika_scienna(x_sciana, cy, z0, szer, wys, kol_tla, kol_kolo, kol_pas):
    """Minimalistyczna grafika w cienkiej dębowej ramie na ścianie zachodniej (x_sciana = 13655, patrzy na +X)."""
    o = []
    # Rama dębowa 18 mm
    o.append(pudlo(x_sciana, x_sciana + 20, cy - szer / 2, cy + szer / 2, z0, z0 + wys, 'dab_j5', r=1))
    # Passe-partout kremowe
    o.append(pudlo(x_sciana + 20, x_sciana + 22, cy - szer / 2 + 16, cy + szer / 2 - 16, z0 + 16, z0 + wys - 16, 'krem_5', r=0))
    # Pole grafiki (ciepły beż / piasek)
    o.append(pudlo(x_sciana + 22, x_sciana + 23.5, cy - szer / 2 + 46, cy + szer / 2 - 46, z0 + 48, z0 + wys - 48, kol_tla, r=0))
    # Prosty motyw boho/geometryczny: pas u dołu + koło/słońce u góry
    o.append(pudlo(x_sciana + 23.5, x_sciana + 25, cy - szer / 2 + 46, cy + szer / 2 - 46, z0 + 48, z0 + wys * 0.36, kol_pas, r=0))
    o.append(walec_x(cy + szer * 0.06, z0 + wys * 0.62, x_sciana + 23.5, x_sciana + 25.5, min(szer, wys) * 0.17, kol_kolo, n=28))
    return o


def ramka_polka(x_sciana, cy, z0, szer, wys, kol_tla, kol_mot):
    """Mały oprawiony obrazek oparty na półce nad biurkiem (x_sciana = 17475, patrzy na -X)."""
    o = []
    o.append(pudlo(x_sciana - 18, x_sciana - 2, cy - szer / 2, cy + szer / 2, z0, z0 + wys, 'dab_j5', r=1))
    o.append(pudlo(x_sciana - 20, x_sciana - 18, cy - szer / 2 + 12, cy + szer / 2 - 12, z0 + 12, z0 + wys - 12, 'krem_5', r=0))
    o.append(pudlo(x_sciana - 21.5, x_sciana - 20, cy - szer / 2 + 30, cy + szer / 2 - 30, z0 + 32, z0 + wys - 32, kol_tla, r=0))
    o.append(walec_x(cy, z0 + wys * 0.54, x_sciana - 23, x_sciana - 21.5, min(szer, wys) * 0.19, kol_mot, n=24))
    return o


def drewniane_autko(cx, cy, z0, kat_deg=180, kol='bez_c', sk=1.0):
    """Małe drewniane autko/modelik w ciepłych barwach na półkę nad biurkiem."""
    loc = []
    loc.append(pudlo(-58 * sk, 58 * sk, -28 * sk, 28 * sk, 16 * sk, 44 * sk, 'dab_j5', r=6))
    loc.append(pudlo(-28 * sk, 24 * sk, -24 * sk, 24 * sk, 42 * sk, 70 * sk, kol, r=6))
    for lx in (-34 * sk, 34 * sk):
        loc.append(walec_y(lx, 18 * sk, -33 * sk, -25 * sk, 17 * sk, 'uchwyt_5', n=18))
        loc.append(walec_y(lx, 18 * sk, 25 * sk, 33 * sk, 17 * sk, 'uchwyt_5', n=18))
    Rz = np.array(rotm('z', kat_deg))
    return [q.T(Rz, [cx, cy, z0]) for q in loc]


def roslinka_bez(cx, cy, z0, sk=1.0):
    """Mała roślinka doniczkowa w ciepłej kremowej doniczce na półkę nad biurkiem."""
    o = []
    o.append(toczony(cx, cy, [(0, z0), (40 * sk, z0), (50 * sk, z0 + 92 * sk), (44 * sk, z0 + 94 * sk), (0, z0 + 86 * sk)], 'krem_5', n=28))
    o.append(walec(cx, cy, z0 + 78 * sk, z0 + 88 * sk, 42 * sk, 'bez_c', n=20))
    for j in range(10):
        ang = j * 2.399
        rr = (38 + (j % 3) * 18) * sk
        dz = (128 + (j % 4) * 18) * sk
        lx, ly = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        o.append(rura([(cx, cy, z0 + 84 * sk), (lx, ly, z0 + dz)], 2.2 * sk, 'oliwka_5'))
        o.append(poducha(lx - 17 * sk, lx + 17 * sk, ly - 11 * sk, ly + 11 * sk, z0 + dz - 3 * sk, z0 + dz + 4 * sk, 'oliwka_5', r=7 * sk, puch=2))
    return o


def dodatki():
    """Komplet beżowo-dębowych dekoracji pokoju 2.05: grafiki nad łóżkiem, półka nad biurkiem i drewniane klocki na dywanie."""
    o = []
    # 1. Dwie minimalistyczne grafiki w cienkich dębowych ramach na ścianie W (x = 13655) nad oparciem M10
    o += grafika_scienna(13655, -12180, 1290, 420, 520, 'bez_j', 'terak_5', 'akcent5')
    o += grafika_scienna(13655, -11630, 1290, 420, 520, 'krem_5', 'bez_c', 'tapicer5')

    # 2. Półka nad biurkiem M04 (x = 17285..17475, y = -11580..-10280, z = 1374):
    # książki w ciepłych beżach, dwie ramki, drewniane autka, pudełko i mała roślinka
    # (przy y = -11580 skos ma H ~ 1640, więc po stronie południowej niższe przedmioty, wyższe ku oknu)
    o += drewniane_autko(17380, -11430, 1374, kat_deg=90, kol='terak_5', sk=1.0)
    o += drewniane_autko(17380, -11260, 1374, kat_deg=85, kol='bez_c', sk=0.95)
    # Beżowe pudełko organizer
    o.append(pudlo(17315, 17455, -11150, -10930, 1374, 1510, 'bez_j', r=6))
    o.append(pudlo(17310, 17460, -11155, -10925, 1502, 1528, 'akcent5', r=4))
    # Dwie małe ramki oparte przy ścianie E (w strefie wysokiej pod sufitem)
    o += ramka_polka(17475, -10770, 1374, 210, 265, 'bez_j', 'bez_c')
    o += ramka_polka(17475, -10540, 1374, 190, 235, 'krem_5', 'terak_5')
    # Mała roślinka przy północnym końcu półki (najbliżej okna O8!)
    o += roslinka_bez(17375, -10360, 1374, sk=0.98)

    # 3. Kilka schludnych drewnianych klocków (wieżyczka i domek) na dywanie M09 (x=13980..16130, y=-11040..-9540, z=12)
    bx, by, bz = 14880, -10380, 12
    # Podstawa i drewniana budowla z klocków w ciepłej naturalnej palecie
    o.append(pudlo(bx, bx + 180, by, by + 120, bz, bz + 34, 'dab_j5', r=3))
    o.append(pudlo(bx + 14, bx + 64, by + 16, by + 66, bz + 34, bz + 124, 'krem_5', r=3))
    o.append(pudlo(bx + 116, bx + 166, by + 16, by + 66, bz + 34, bz + 124, 'bez_j', r=3))
    o.append(pudlo(bx + 8, bx + 172, by + 14, by + 68, bz + 124, bz + 154, 'bez_c', r=3))
    o.append(pudlo(bx + 54, bx + 126, by + 20, by + 62, bz + 154, bz + 206, 'terak_5', r=3))
    # Kilka luźnych klocków obok
    for dx, dy, wx, wy, hh, mk in [
        (220, 25, 48, 48, 48, 'dab_j5'),
        (278, -10, 82, 34, 34, 'bez_c'),
        (205, -45, 44, 44, 44, 'oliwka_5'),
        (-68, 40, 52, 36, 36, 'krem_5'),
        (-55, -25, 40, 40, 62, 'terak_5'),
    ]:
        o.append(pudlo(bx + dx, bx + dx + wx, by + dy, by + dy + wy, bz, bz + hh, mk, r=3))

    return razem(o, 'dek205')
