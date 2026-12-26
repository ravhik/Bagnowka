"""Wyposażenie 2.04 dla chłopca, który buduje z LEGO (P-255, P-256): kolory, tapeta i budowle do wizualizacji. Mm, osie budynku, h od posadzki."""
import numpy as np
from bagnowka.ksztalt import Czesc, pudlo, walec, wyciag

PALETA = dict(akcent4='6f8798', front_j='ebe9e3', granat_m='48647c', uchwyt_s='26292c', witr='2e3134', fronty='c3c7c7', dab_j='cdae86', tapicer='8495a0', lego_cz='c4281c', lego_n='1e5aa8', lego_z='f2c01e', lego_b='f1f1ec', lego_ziel='4b9f4a', lego_szary='9ba19d', lego_k='e0683c')


def razem(cc):
    """Scala części po kolorze w jedną siatkę, żeby scena nie miała tysięcy obiektów."""
    w = {}
    for c in cc:
        w.setdefault(c.mat, []).append(c)
    out = []
    for m, q in w.items():
        V, F, n = [], [], 0
        for c in q:
            V.append(c.V); F.append(c.F + n); n += len(c.V)
        out.append(Czesc(np.vstack(V), np.vstack(F), m, 'lego'))
    return out


def klocek(x, y, z, nx, ny, kol, h=9.6, wypustki=False):
    o = [pudlo(x + .15, x + 8 * nx - .15, y + .15, y + 8 * ny - .15, z, z + h - .15, kol)]
    if wypustki:
        o += [walec(x + 8 * i + 4, y + 8 * j + 4, z + h - .2, z + h + 1.6, 2.4, kol, n=10) for i in range(nx) for j in range(ny)]
    return o


def dom(x, y, z, nx, ny, pietra, kolory, okno='szyba', dach='lego_szary'):
    """Ściany z klocków 2 × 4 na mijankę, okna co drugie pole, płaski dach z wypustkami."""
    o = []
    for p in range(pietra):
        k = kolory[p // 6 % len(kolory)]
        zz = z + 9.6 * p
        s = 2 if p % 2 else 0
        for sy in (0, ny - 2):
            i = -s
            while i < nx:
                a, b = max(i, 0), min(i + 4, nx)
                if not (p % 6 in (2, 3, 4) and a // 4 % 2 == (0 if sy else 1) and 0 < a < nx - 4):
                    o += klocek(x + 8 * a, y + 8 * sy, zz, b - a, 2, k)
                else:
                    o.append(pudlo(x + 8 * a, x + 8 * b, y + 8 * sy + 5, y + 8 * sy + 9, zz, zz + 9.6, okno))
                i += 4
        for sx in (0, nx - 2):
            for j in range(2, ny - 2, 4):
                o += klocek(x + 8 * sx, y + 8 * j, zz, 2, min(4, ny - 2 - j), k)
    zz = z + 9.6 * pietra
    o += klocek(x - 4, y - 4, zz, nx + 1, ny + 1, dach, 3.2, True)
    o += klocek(x + 16, y + 16, zz + 3.2, 4, 4, kolory[-1], 9.6, True)
    return o


def plyta(x, y, z, n, kol):
    o = [pudlo(x, x + 8 * n, y, y + 8 * n, z, z + 2, kol)]
    return o + [walec(x + 8 * i + 4, y + 8 * j + 4, z + 2, z + 3.6, 2.4, kol, n=6) for i in range(n) for j in range(n)]


def lego():
    """Miasto na blacie C04, budowa na dywanie i budynki w witrynie; auta dokłada render_pd.py."""
    o = []
    x, y, z = 15470, -5065, 740
    o += plyta(x, y, z, 48, 'lego_ziel') + plyta(x + 386, y, z, 48, 'lego_szary')
    o += dom(x + 24, y + 176, z + 3, 18, 14, 18, ['lego_cz', 'lego_b'])
    o += dom(x + 216, y + 200, z + 3, 14, 12, 26, ['lego_n', 'lego_z'])
    o += dom(x + 420, y + 176, z + 3, 20, 14, 12, ['lego_b', 'lego_k'])
    for i in range(3):
        o += klocek(x + 420 + 100 * i, y + 60 + 16 * (i % 2), z + 6, 8, 4, ['lego_cz', 'lego_z', 'lego_n'][i], 9.6)
        o += klocek(x + 436 + 100 * i, y + 60 + 16 * (i % 2), z + 15.6, 4, 4, 'szyba', 9.6)
    # niedokończona budowla na dywanie
    x, y, z = 14250, -7000, 13
    o += plyta(x, y, z, 32, 'lego_szary') + dom(x + 40, y + 60, z + 3, 20, 16, 9, ['lego_k', 'lego_b'])
    for i, k in enumerate(['lego_cz', 'lego_z', 'lego_n', 'lego_ziel', 'lego_b', 'lego_k', 'lego_n', 'lego_z']):
        o += klocek(x + 300 + 47 * (i % 4), y - 30 + 61 * (i // 4) + 11 * (i % 3), z, 4, 2, k, 9.6, True)
    # witryna C06: budynki obok aut, na trzech poziomach
    o += dom(15210, -4930, 132, 16, 14, 26, ['lego_z', 'lego_n']) + dom(14640, -4930, 484, 16, 14, 24, ['lego_b', 'lego_k']) + dom(15210, -4930, 832, 16, 14, 22, ['lego_cz', 'lego_b'])
    return razem(o)


def tapeta(H):
    """Płat ściany zachodniej przycięty do połaci, licem 2 mm przed tynkiem."""
    from shapely.geometry import Polygon
    ys = np.linspace(-8304, -4619, 80)
    return [wyciag(Polygon([(-8304, 0), (-4619, 0), *[(y, H(12320, y, 4) - 1) for y in ys[::-1]]]), 12314.6, 12316.6, 'TAPETA204', 'yz')]
