"""Strefa czytania w holu 2.01 (H03): kolory i miękkie wyposażenie. Mm, lokalnie x wzdłuż ściany (0 = południe), y od lica w głąb."""
import math
import numpy as np
from bagnowka.ksztalt import Czesc

# Własne nazwy, bo palety pokoi 2.02 i 2.04 nadpisują wspólne akcenty.
PALETA = dict(akcent_h_owies='ded3c2', akcent_h_szalwia='8e8f7f', akcent_h_piasek='c2ab8c', akcent_h_krem='efe8dc', akcent_h_pled='a8977f')


def poduszka(q, y, s, h, t, mat, strona=1, pochyl=12, skret=0, z0=416, n=40):
    """Poduszka ze ściągniętymi rogami oparta o bok siedziska. q — środek podstawy na x, strona 1 = oparta o południe, -1 = o północ."""
    g = np.linspace(-1, 1, n + 1)
    g = np.sin(g * math.pi / 2)                       # gęściej przy szwie
    u, v = np.meshgrid(g, g, indexing='ij')
    a = s / 2 * u * (1 - .045 * (1 - v ** 2))
    z = h / 2 * (1 + v * (1 - .045 * (1 - u ** 2)))
    gr = t / 2 * ((1 - u ** 2) * (1 - v ** 2)) ** .42 * (1 - .10 * v)
    k, f = math.radians(pochyl), math.radians(skret)
    V, F = [], []
    m = n + 1
    for znak in (1, -1):
        b = znak * gr
        nn = b * math.cos(k) - z * math.sin(k)
        zz = b * math.sin(k) + z * math.cos(k)
        V.append(np.stack([q + strona * (nn * math.cos(f) - a * math.sin(f)), y + nn * math.sin(f) + a * math.cos(f), z0 + zz], -1).reshape(-1, 3))
        o = 0 if znak == 1 else m * m
        for i in range(n):
            for j in range(n):
                p = [o + i * m + j, o + (i + 1) * m + j, o + (i + 1) * m + j + 1, o + i * m + j + 1]
                if znak * strona < 0:
                    p = p[::-1]
                F += [(p[0], p[1], p[2]), (p[0], p[2], p[3])]
    return Czesc(np.vstack(V), np.array(F), mat, 'miękki poduszka')


def pled(x0, x1, mat, z=434, gleb=470, zwis=215, n=64):
    """Pled złożony wzdłuż, przerzucony przez krawędź siedziska, z naturalnymi fałdami."""
    r = 26
    prof = [(y, z + 7, 0.) for y in np.linspace(gleb, r, 26)]
    prof += [(r - (r + 10) * math.sin(t), z + 7 - r * (1 - math.cos(t)), t / math.pi) for t in np.linspace(.12, math.pi / 2, 9)]
    prof += [(-10, zz, .5 + .5 * j / 22) for j, zz in enumerate(np.linspace(z - r - 6, z - zwis, 23))]
    X = np.linspace(0, 1, n + 1)
    V = []
    for y, zz, w in prof:
        fala = np.sin(X * 17 + .5) * .6 + np.sin(X * 31 + 1.7) * .4
        am = 2 + 9 * w
        if w == 0:
            V += [(x0 + (x1 - x0) * q + 10 * math.sin(y / 120), y, zz + am * (1 + f)) for q, f in zip(X, fala)]
        else:
            V += [(x0 + (x1 - x0) * q + 6 * w * math.sin(q * 9), y - am * (1 + f) * min(1, 2 * w), zz + am * (1 + f) * max(0, 1 - 2 * w)) for q, f in zip(X, fala)]
    m = n + 1
    F = []
    for i in range(len(prof) - 1):
        for j in range(n):
            a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j
            F += [(a, b, c), (a, c, d)]
    return Czesc(np.array(V, float), np.array(F), mat, 'miękki pled')
