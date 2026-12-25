# -*- coding: utf-8 -*-
"""Pętla dwunitkowa w dowolnym obrysie ortogonalnym (pokój w kształcie L, wnęki, przeszkody) — uzupełnienie petle_podlogowe.slimak.

Metoda: posadzka jest dzielona na komórki 2T × 2T. Po komórkach idzie spirala wzdłuż ścian (drzewo rozpinające), a rura obiega ją z obu stron,
więc zasilanie i powrót leżą obok siebie, nie krzyżują się i pokrywają całe pole (P-01). Pasy przy oknach do podłogi mają komórki o połowie
rozstawu (P-02). Wszystkie wymiary w mm. Moduł niczego nie zapisuje."""
import math

from shapely.geometry import LineString, Point, box

import petle_podlogowe as PP

R = PP.R_GIECIA
KIER = [(1, 0), (0, 1), (-1, 0), (0, -1)]             # E, N, W, S


def podzial(a, b, T):
    """Osie rur w przedziale: parzysta liczba komórek o rozstawie najbliższym T."""
    n = 2 * max(1, round((b - a) / (2 * T)))
    t = (b - a) / n
    return [a + t * (i + .5) for i in range(n)], [t] * n


def siatka(wezly, T):
    """wezly = [w0, (w1, T1 | None), ...]: kolejne granice przedziałów, z rozstawem przedziału kończącego się w tej granicy."""
    osie, kroki = [], []
    a = wezly[0]
    for w in wezly[1:]:
        b, t = w if isinstance(w, (tuple, list)) else (w, None)
        o, k = podzial(a, b, t or T)
        osie += o
        kroki += k
        a = b
    return osie, kroki


def komorki(xs, dx, ys, dy, pole, przeszkody=None):
    """Komórki podwójne w całości leżące w polu, których rury (z dojściami do sąsiednich komórek) nie dotykają przeszkód."""
    out = set()
    for i in range(0, len(xs), 2):
        for j in range(0, len(ys), 2):
            if pole.covers(box(xs[i] - dx[i] / 2 + 1, ys[j] - dy[j] / 2 + 1, xs[i + 1] + dx[i + 1] / 2 - 1, ys[j + 1] + dy[j + 1] / 2 - 1)):
                if przeszkody is not None:
                    a, b, c, d = xs[i], ys[j], xs[i + 1], ys[j + 1]
                    if box(a, b, c, d).exterior.intersects(przeszkody):
                        continue
                out.add((i // 2, j // 2))
    return out


def drzewo(kom, start, kier, reka, wolno=lambda a, b: True):
    """Drzewo po komórkach: zawsze najpierw skręt w stronę ściany (reka = +1 lewa, −1 prawa), potem prosto, potem w drugą stronę."""
    kraw, odw = set(), {start}
    stos = [(start, kier, None)]
    # przeszukiwanie w głąb bez rekurencji
    stos = [[start, kier, 0]]
    while stos:
        c, d, n = stos[-1]
        kol = (d + reka, d, d - reka, d + 2)
        if n >= 4:
            stos.pop()
            continue
        stos[-1][2] += 1
        k = kol[n] % 4
        q = (c[0] + KIER[k][0], c[1] + KIER[k][1])
        if q in kom and q not in odw and wolno(c, q):
            odw.add(q)
            kraw.add(frozenset((c, q)))
            stos.append([q, k, 0])
    return kraw, odw


def obieg(kraw, odw, wej, bok):
    """Węzły rury dookoła drzewa, przecięte w komórce wejścia po stronie bok ('N','E','S','W')."""
    ma = lambda a, k: frozenset((a, (a[0] + KIER[k][0], a[1] + KIER[k][1]))) in kraw
    S = {}

    def lacz(a, b):
        S.setdefault(a, []).append(b)
        S.setdefault(b, []).append(a)
    for (I, J) in odw:
        a, b, c, d = (2 * I, 2 * J), (2 * I + 1, 2 * J), (2 * I + 1, 2 * J + 1), (2 * I, 2 * J + 1)
        for k, (p, q) in {3: (a, b), 0: (b, c), 1: (c, d), 2: (d, a)}.items():
            if ma((I, J), k):
                if k in (0, 1):
                    z = KIER[k]
                    lacz(p, (p[0] + z[0], p[1] + z[1]))
                    lacz(q, (q[0] + z[0], q[1] + z[1]))
            else:
                lacz(p, q)
    I, J = wej
    p, q = {"S": ((2 * I, 2 * J), (2 * I + 1, 2 * J)), "E": ((2 * I + 1, 2 * J), (2 * I + 1, 2 * J + 1)),
            "N": ((2 * I + 1, 2 * J + 1), (2 * I, 2 * J + 1)), "W": ((2 * I, 2 * J + 1), (2 * I, 2 * J))}[bok]
    if q not in S[p]:
        raise ValueError(f"wejście {wej}/{bok} nie leży na brzegu pola")
    droga, pop, cur = [p], q, p
    while cur != q:
        n = [v for v in S[cur] if v != pop]
        pop, cur = cur, n[0]
        droga.append(cur)
    if len(droga) != 4 * len(odw):
        raise ValueError("obieg nie obejmuje całego pola")
    return droga


def prosto(pts):
    out = [pts[0]]
    for a, b, c in zip(pts[:-2], pts[1:-1], pts[2:]):
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > .5:
            out.append(b)
    return out + [pts[-1]]


def bez_esow(p, r=R):
    """Dwa kolejne zawroty na zbyt krótkim wspólnym ramieniu (środek ślimaka) zastępuje jednym przejściem na następną oś."""
    p, i = list(p), 1
    while i < len(p) - 4:
        a, b, c, d = p[i:i + 4]
        q0, q5 = p[i - 1], p[i + 4]
        w = lambda s, t: (t[0] - s[0], t[1] - s[1])
        x = lambda s, t: s[0] * t[1] - s[1] * t[0]
        k = [x(w(q0, a), w(a, b)), x(w(a, b), w(b, c)), x(w(b, c), w(c, d)), x(w(c, d), w(d, q5))]
        if k[0] * k[1] > 0 and k[2] * k[3] > 0 and k[1] * k[2] < 0 and max(math.dist(a, b), math.dist(c, d)) < 2 * r - 1 and math.dist(b, c) < 2 * r + 220:
            m = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
            f = lambda q: (q[0], m[1]) if abs(b[0] - c[0]) < 1 else (m[0], q[1])
            p[i:i + 4] = [f(a), f(d)]
        i += 1
    return prosto(p)


def ostre(g, lim=35):
    """Załamania rury ostrzejsze niż lim stopni: [(x, y, kąt)]. Uzupełnia kontrolę promienia, która widzi tylko łuki."""
    c, o = list(g.coords), []
    c = [c[0]] + [q for s, q in zip(c, c[1:]) if math.dist(s, q) > .05]
    for a, b, d in zip(c, c[1:], c[2:]):
        t = abs((math.degrees(math.atan2(d[1] - b[1], d[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])) + 180) % 360 - 180)
        if t > lim:
            o.append((round(b[0]), round(b[1]), round(t)))
    return o


def luki(pts, r=R, n=8):
    """Zaokrąglenie łamanej. Zawrót węższy niż 2r jest poszerzany do 2r na długości 250 mm. Zwraca (punkty, najmniejszy promień)."""
    p = bez_esow(prosto(pts), r)
    seg = [math.dist(a, b) for a, b in zip(p, p[1:])]
    u = [((b[0] - a[0]) / s, (b[1] - a[1]) / s) for a, b, s in zip(p, p[1:], seg)]
    skret = [u[i][0] * u[i + 1][1] - u[i][1] * u[i + 1][0] for i in range(len(u) - 1)]
    out, rmin, i = [p[0]], r, 1

    def luk(c, a0, da, rr, m=n):
        return [(c[0] + rr * math.cos(a0 + da * k / m), c[1] + rr * math.sin(a0 + da * k / m)) for k in range(m + 1)]
    while i < len(p) - 1:
        s = skret[i - 1]
        # zawrót: dwa skręty w tę samą stronę, odcinek krótszy niż 2r, ramiona dość długie
        if i < len(p) - 2 and s * skret[i] > 0 and seg[i] < 2 * r - 1 and min(seg[i - 1], seg[i + 1]) >= r + 60:
            d = seg[i]
            e = (2 * r - d) / 2
            a, v = u[i - 1], u[i]
            m = ((p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2)
            c = (m[0] - a[0] * r, m[1] - a[1] * r)
            L = max(min(170, seg[i - 1] - 2 * r, seg[i + 1] - 2 * r), 30)    # reszta ramienia zostaje na sąsiedni łuk
            out.append((p[i][0] - a[0] * (r + L), p[i][1] - a[1] * (r + L)))
            zn = 1 if s > 0 else -1
            out += luk(c, math.atan2(-v[1], -v[0]), zn * math.pi, r, 14)
            out.append((p[i + 1][0] - a[0] * (r + L), p[i + 1][1] - a[1] * (r + L)))
            i += 2
            continue
        # uskok: dwa przeciwne skręty bliżej niż 2r — łagodne przejście ukośne o pełnym promieniu
        if i < len(p) - 2 and s * skret[i] < 0 and seg[i] < 2 * r and min(seg[i - 1], seg[i + 1]) >= 2 * r:
            a, v, d = u[i - 1], u[i], seg[i]
            th = math.acos(1 - d / (2 * r))
            m = ((p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2)
            w = r * math.sin(th)
            A = (m[0] - a[0] * w - v[0] * d / 2, m[1] - a[1] * w - v[1] * d / 2)
            B = (m[0] + a[0] * w + v[0] * d / 2, m[1] + a[1] * w + v[1] * d / 2)
            for k in range(n + 1):
                f = th * k / n
                out.append((A[0] + a[0] * r * math.sin(f) + v[0] * r * (1 - math.cos(f)), A[1] + a[1] * r * math.sin(f) + v[1] * r * (1 - math.cos(f))))
            for k in range(n, -1, -1):
                f = th * k / n
                out.append((B[0] - a[0] * r * math.sin(f) - v[0] * r * (1 - math.cos(f)), B[1] - a[1] * r * math.sin(f) - v[1] * r * (1 - math.cos(f))))
            i += 2
            continue
        wolne1 = seg[i - 1] - (math.dist(out[-1], p[i - 1]) if len(out) > 1 else 0)
        nast = seg[i] / 2 if i < len(p) - 2 else seg[i]
        rr = min(r, wolne1, nast if nast < r else r)
        rr = max(rr, 1)
        rmin = min(rmin, rr)
        t0 = (p[i][0] - u[i - 1][0] * rr, p[i][1] - u[i - 1][1] * rr)
        c = (t0[0] + u[i][0] * rr, t0[1] + u[i][1] * rr)
        out += luk(c, math.atan2(-u[i][1], -u[i][0]), (1 if s > 0 else -1) * math.pi / 2, rr)
        i += 1
    out.append(p[-1])
    cz = [out[0]]
    for q in out[1:]:
        if math.dist(q, cz[-1]) > .5:
            cz.append(q)
    return cz, rmin


def petla(pole, wx, wy, T, wej, bok, okna=(), odwroc=None, przeszkody=None, granice=None):
    """Pętla w polu (wielokąt już odsunięty od ścian i przeszkód). wx, wy — węzły podziału (siatka). wej — punkt przy wejściu, bok — strona wejścia.
    okna — prostokąty przy oknach do podłogi: zasilanie ma dotrzeć tam jako pierwsze. odwroc — wymuszenie zamiany zasilania i powrotu.
    Zwraca słownik: rura (LineString zas. → pow.), zas / pow (połowy), wej_zas, wej_pow, R_min, T_min/T_max, kom, brak (pole bez komórek)."""
    xs, dx = siatka(wx, T)
    ys, dy = siatka(wy, T)
    kom = komorki(xs, dx, ys, dy, pole, przeszkody)
    if not kom:
        raise ValueError("puste pole")
    sr = lambda c: ((xs[2 * c[0]] + xs[2 * c[0] + 1]) / 2, (ys[2 * c[1]] + ys[2 * c[1] + 1]) / 2)
    kb = {"E": 0, "N": 1, "W": 2, "S": 3}[bok]
    brzeg = [c for c in kom if (c[0] + KIER[kb][0], c[1] + KIER[kb][1]) not in kom]
    start = min(brzeg, key=lambda c: math.dist(sr(c), wej))
    naj = None

    def wolno(a, b):                                   # rury między komórkami a i b nie dotykają przeszkód
        if granice is not None and LineString([sr(a), sr(b)]).intersects(granice):
            return False
        if przeszkody is None:
            return True
        if a[0] != b[0]:
            i, j = min(a[0], b[0]), a[1]
            return not any(LineString([(xs[2 * i + 1], y), (xs[2 * i + 2], y)]).intersects(przeszkody) for y in (ys[2 * j], ys[2 * j + 1]))
        i, j = a[0], min(a[1], b[1])
        return not any(LineString([(x, ys[2 * j + 1]), (x, ys[2 * j + 2])]).intersects(przeszkody) for x in (xs[2 * i], xs[2 * i + 1]))
    for kier in range(4):
        if kier == kb:
            continue
        for reka in (1, -1):
            kraw, odw = drzewo(kom, start, kier, reka, wolno)
            dr = obieg(kraw, odw, start, bok)
            pts = [(xs[i], ys[j]) for i, j in dr]
            gl, rm = luki(pts)
            sk = prosto(pts)
            zaw = sum(1 for a, b, c, d in zip(sk, sk[1:], sk[2:], sk[3:]) if math.dist(b, c) < 1.6 * T and
                      ((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) * ((c[0] - b[0]) * (d[1] - c[1]) - (c[1] - b[1]) * (d[0] - c[0])) > 0)
            oc = 1000 * (len(kom) - len(odw)) + (400 if rm < R - 1 else 0) + 3 * (R - rm) + 10 * zaw + len(sk) / 50 + (0 if LineString(gl).is_simple else 2000) + (300 if przeszkody is not None and LineString(gl).intersects(przeszkody) else 0)
            if naj is None or oc < naj[0]:
                naj = (oc, gl, rm, odw, zaw)
    oc, gl, rm, odw, zaw = naj
    L = LineString(gl)

    def pierwsze(l):
        d = []
        for o in okna:
            x = l.intersection(o)
            if not x.is_empty:
                d.append(min(l.project(Point(q)) for g in getattr(x, "geoms", [x]) for q in g.coords))
        return sum(d)
    if okna:
        if pierwsze(L.reverse()) < pierwsze(L):
            L = L.reverse()
    if odwroc:
        L = L.reverse()
    from shapely.ops import substring, unary_union
    pokr = unary_union([box(xs[2 * i] - dx[2 * i] / 2, ys[2 * j] - dy[2 * j] / 2, xs[2 * i + 1] + dx[2 * i + 1] / 2, ys[2 * j + 1] + dy[2 * j + 1] / 2) for i, j in odw])
    return dict(rura=L, zas=substring(L, 0, L.length / 2), pow=substring(L, L.length / 2, L.length), wz=L.coords[0], wp=L.coords[-1], R_min=rm, zawroty=zaw, ocena=oc,
                T=(min(dx + dy), max(dx + dy)), pole=pokr.buffer(1, join_style=2).buffer(-1, join_style=2), start=sr(start), pominiete=len(kom) - len(odw))
