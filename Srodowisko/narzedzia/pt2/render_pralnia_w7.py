"""Blender 5.2 • pralnia W7, etap 1. Najpierw pralnia_w7_wiz.py w Pythonie projektu.
blender -b --factory-startup --python-exit-code 1 -P render_pralnia_w7.py -- abh 1920 140

Materiały, powłoka pokoju, szafa RPral, kosze i korpusy AGD pochodzą z render_pralnia_w6.py bez zmian."""
from math import cos, pi, sin, tanh
from pathlib import Path
import json
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pralnia_materialy as mat
import render_pralnia_w6 as w6
from render_pralnia_w6 import (C, MM, bottle, curve, label, linen, loft, mesh, obrot, panel, pojemnik, rod, rounded,
                               sloik, splot, walec)

D = mat.D
OUT = mat.ROOT/'Srodowisko/_build/W7/widoki'
D.__dict__.update(json.loads((OUT/'scena.json').read_text('utf8')))
w6.OUT = OUT
W, E, S, N = w6.W, w6.E, w6.S, w6.N
K, ST = D.cfg, D.stale


def plyta(n, pts, z0, z1, m):
    """Płyta o dowolnym obrysie XY."""
    k = len(pts)
    v = [(x, y, z) for z in (z0, z1) for x, y in pts]
    ob = mesh(n, v, [tuple(reversed(range(k))), tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], m, 0, False)
    bv = ob.modifiers.new('Faza', 'BEVEL')
    bv.width, bv.segments = 1.8*MM, 2
    return ob


def miekka(n, pts, rad, m):
    """Przewód lub wąż o łagodnych łukach."""
    cu = bpy.data.curves.new(n, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', rad*MM, 4
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts)-1)
    for q, c in zip(sp.bezier_points, pts):
        q.co = Vector(c)*MM
        q.handle_left_type = q.handle_right_type = 'AUTO'
    ob = bpy.data.objects.new(n, cu)
    bpy.context.collection.objects.link(ob)
    cu.materials.append(C[m])
    return ob


def uchwyt(x, y, z0, z1):
    curve('Uchwyt', [(x, y, z0), (x+25, y, z0), (x+25, y, z1), (x, y, z1)], 5, 'braz')


# --------------------------------------------------------------- słupek AGD
def slupek(mode):
    s = K['slupek']
    x0, y0, _, lico, nl, _ = ST['lewy bok']
    np, yp = ST['prawy bok'][1], ST['prawy bok'][4]
    H = D.H
    sz, bl = s['szafka'], s['blenda']
    panel('Lewy bok słupka', (x0, y0, 0, lico, nl, H))
    panel('Prawy bok zdejmowany', (x0+2, np, 4, lico, yp, sz['spod']-2))
    panel('Bok szafki górnej', (x0, np, sz['spod'], lico, yp, H))
    # Oba urządzenia bez szczeliny między nóżkami a łącznikiem.
    for n, a, b, c, d, h, zp in D.slupek:
        w6.maszyna(n, a, b, c, d, h, zp)
    q = ST['łącznik']
    panel('Łącznik', (q[0], q[1], q[2], q[3]+1, q[4], q[5]+15), 'agd_biel', 2)
    panel('Wysuwana półka', (q[0]+20, q[1]+14, q[2]+9, q[3]+6, q[4]-14, q[2]+31), 'osprzet', 2)
    panel('Podchwyt półki', (q[3]+4, (nl+np)/2-70, q[2]+9, q[3]+7, (nl+np)/2+70, q[2]+16), 'stal_c', .5)
    panel('Blenda', (lico-19, nl+2, bl['spod'], lico, np-2, bl['gora']))
    for j in range(5):
        z = bl['spod']+25+j*14
        panel('Szczelina', (lico, nl+70, z, lico+1, np-70, z+5), 'stal_c', .4)
    xt = x0+s['odpowietrzenie_tyl']
    panel('Wieniec dolny', (xt, nl, sz['spod'], lico-20, np, sz['spod']+18))
    mid = (nl+np)/2
    for a, b, sign in ((nl+2, mid-1.5, 1), (mid+1.5, np-2, -1)):
        panel('Front szafki', (lico-19, a, sz['spod']+2, lico, b, H-3))
        uchwyt(lico, mid-sign*27, sz['spod']+48, sz['spod']+172)
    panel('Tło szafki', (lico-30, nl, sz['spod']+18, lico-22, np, H-2), 'stal_c', 0)


# --------------------------------------------------------------- blat, zsyp i szafka serwisowa
def blat(mode):
    x, a, _, u, b, h = ST['blat']
    panel('Blat dębowy', (x, a, h-32, u, b, h), 'dab_blat', 2)
    panel('Profil', (u-70, a, 828, u-30, b, 868), 'korpus')
    x0, y0, z0, x1, y1, z1 = ST['CO02']
    panel('CO02', (x0, y0, z0, x0+7, y1, z1), 'din_szafa')
    panel('Panel CO02', (x1-14, y0, z0, x1, y1, z1), 'korpus')
    walec('Zamek', ((y0+y1)/2, z1-64), 12, x1, x1+2, C['stal'], 'x')
    for i, it in enumerate(D.kosze):
        w6.basket(it, i)
    ch = D.f['zsyp']
    _, l, z, _, r, _ = ST['zsyp']
    d, q = ch['odbiornik'][1], ch['gora']
    for y in (l, r-18):
        panel('Bok zsypu', (x, y, z, x+d-18, y+18, D.H))
    panel('Maskownica', (x+d-18, l, q, x+d, r, D.H))
    panel('Dno', (x, l+18, z, x+d-18, r-18, z+18), 'korpus')
    panel('Klapa', (x+d-18, l+2, z+3, x+d, r-2, q-3))
    c = (l+r)/2
    curve('Uchwyt', [(x+d, c-80, z+52), (x+d+25, c-80, z+52), (x+d+25, c+80, z+52), (x+d, c+80, z+52)], 5, 'braz')
    # Szafka serwisowa: na dole woda, wyżej gniazda, nad nimi stała blenda w linii zsypu.
    lo, hi = ST['szafka serwisowa, dół'], ST['szafka serwisowa, góra']
    panel('Szafka wody', (lo[0], lo[1]+1, lo[2], lo[3]-19, lo[4], lo[5]))
    panel('Drzwiczki wody', (lo[3]-18, lo[1]+3, lo[2]+3, lo[3], lo[4]-3, lo[5]-3))
    panel('Szafka gniazd', (hi[0], hi[1]+1, hi[2], hi[3]-19, hi[4], D.H))
    panel('Drzwiczki gniazd', (hi[3]-18, hi[1]+2, hi[2]+3, hi[3], hi[4]-2, q-3))
    panel('Blenda nad gniazdami', (hi[3]-18, hi[1], q, hi[3], hi[4], D.H))
    for x1, zz in ((lo[3], (lo[2]+lo[5])/2), (hi[3], hi[2]+52)):
        curve('Uchwyt', [(x1, lo[1]+50, zz-34), (x1+20, lo[1]+50, zz-34), (x1+20, lo[1]+50, zz+34), (x1, lo[1]+50, zz+34)], 4, 'braz')
    w6.szafka_otwarta(mode)
    cb = D.f['wiszaca']
    panel('LED nad blatem', (W+cb['glebokosc']-60, cb['y'][0]+25, cb['z'][0]-6, W+cb['glebokosc']-35, cb['y'][1]-25, cb['z'][0]), 'led_pr', 1)
    for j, m in enumerate(['tk_bez', 'tk_biala', 'szalwia']):
        linen(x+380, a+285, h+j*51, 355, 276, m, j)


# --------------------------------------------------------------- suszarki ścienne i pranie
def suszarka_scienna(d, otwarta):
    s = K['suszarki']
    z, (a, b) = d['z'], d['y']
    L = s['wysieg']-40
    p = (lambda u, dz=0: (W+32+u, z+dz)) if otwarta else (lambda u, dz=0: (W+48+dz*.6, z-u))
    for y in (a+9, b-9):
        panel('Płytka ścienna', (W, y-9, z-42, W+14, y+9, z+42), 'osprzet', 2)
        walec('Sworzeń', (W+32 if otwarta else W+40, z), 8, y-9, y+9, C['stal'], 'y', 20)
        panel('Zawias', (W+12, y-6, z-12, W+36, y+6, z+12), 'osprzet', 2)
        x0, z0 = p(0)
        x1, z1 = p(L)
        panel('Ramię', (min(x0, x1)-(0 if otwarta else 7), y-6, min(z0, z1)-(9 if otwarta else 0), max(x0, x1)+(0 if otwarta else 7), y+6, max(z0, z1)+(9 if otwarta else 0)), 'osprzet', 2)
        if otwarta:
            rod('Podpora', (W+16, y, z-190), (W+32+L*.48, y, z-8), 5, 'osprzet')
        else:
            rod('Podpora', (W+16, y, z-190), (W+44, y, z-L*.48), 5, 'osprzet')
    for j in range(s['prety']):
        x, zz = p(18+(L-30)*j/(s['prety']-1))
        rod('Pręt', (x, a+9, zz), (x, b-9, zz), 4.2, 'osprzet')
    return [p(18+(L-30)*j/(s['prety']-1)) for j in range(s['prety'])]


def ubranie(x, z, y0, y1, przod, tyl, kolor, seed, rekawy=False):
    """Tkanina przewieszona przez pręt. przod i tyl to długości zwisu."""
    nu, nv = 56, 34
    rows = []
    for i in range(nu+1):
        t = 2*i/nu-1
        dl = przod if t > 0 else tyl
        zw = abs(t)
        fala = min(1, zw*2.4)
        row = []
        for k in range(nv+1):
            f = k/nv
            szer = 1+.035*zw*sin(seed+3*f)
            yy = (y0+y1)/2+(f-.5)*(y1-y0)*szer+3*sin(zw*6+seed)
            fa = fala*(6.5*sin(f*13+seed)+3.6*sin(f*29+seed*2+zw*2.2))
            xx = x+8.5*tanh(t*18)+(1 if t > 0 else -1)*(fa*.55+4*zw)
            zz = z+6-zw*dl+(5*sin(f*9+seed)*zw)
            row.append((xx, yy, zz))
        rows.append(row)
    n = nv+1
    faces = [(i*n+k, i*n+k+1, (i+1)*n+k+1, (i+1)*n+k) for i in range(nu) for k in range(nv)]
    ob = mesh('Pranie', [v for r in rows for v in r], faces, kolor, 2.2)
    sd = ob.modifiers.new('Gładko', 'SUBSURF')
    sd.levels = sd.render_levels = 1
    for k in (0, nv):
        curve('Szew', [rows[i][k] for i in range(0, nu+1, 2)], 1.2, kolor)


def strefa_suszenia(mode):
    q = ST['półka nad suszarkami']
    panel('Półka nad suszarkami', (q[0], q[1]+1, q[2], q[3], q[4]-1, q[5]), 'dab_blat', 2)
    panel('LED pod półką', (q[3]-50, q[1]+20, q[2]-6, q[3]-25, q[4]-20, q[2]), 'led_pr', 1)
    for y in (q[1]+168, q[4]-168):
        splot(W+150, y, q[5]+1, 112, 122, 165)
    otw = RAZEM
    dol, gora = D.suszarki
    pd = suszarka_scienna(dol, otw)
    pg = suszarka_scienna(gora, otw)
    if not otw:
        return
    a, b = dol['y']
    g = lambda j, *r: ubranie(pg[j][0], pg[j][1], *r)
    d = lambda j, *r: ubranie(pd[j][0], pd[j][1], *r)
    # Góra: ręczniki i koszulki, dół: poszewki, spodnie i ściereczki. Co drugi pręt wolny.
    g(0, a+40, b-60, 560, 540, 'tk_biala', 1)
    g(2, a+50, a+300, 610, 590, 'tk_bez', 2.3)
    g(2, a+330, b-40, 420, 400, 'szalwia', 4.1)
    g(5, a+45, a+345, 640, 600, 'tk_biala', 5.2)
    g(7, b-250, b-35, 470, 455, 'tk_bez', 6.7)
    d(0, a+35, b-40, 640, 600, 'tk_bez', 2.9)
    d(3, a+40, a+340, 520, 505, 'szalwia', 1.7)
    d(3, b-230, b-40, 690, 660, 'tk_biala', 3.8)
    d(6, a+60, a+420, 590, 560, 'tk_biala', 6.1)
    d(7, b-165, b-30, 360, 345, 'szalwia', .8)


# --------------------------------------------------------------- narożnik KS1
def kanister(x, y, z, h, w, g, m, tekst):
    """Duża butelka płynu z uchwytem, przodem do -y."""
    def ring(zz, fx, fy, dx=0):
        return [(x+dx+u*w/2*fx, y+v*g/2*fy, z+zz) for i in range(56) for u, v in [rounded(i*pi/28, .5)]]
    loft('Butelka', [ring(0, .9, .88), ring(4, 1, 1), ring(h*.66, 1, 1), ring(h*.76, .93, .95), ring(h*.85, .62, .74, -w*.1), ring(h*.89, .4, .5, -w*.14)], m, cap=True)
    walec('Korek', (x-w*.14, y), w*.2, z+h*.88, z+h, C['epdm' if m != 'but_bursz' else 'osprzet'], seg=40)
    curve('Ucho', [(x+w*.1+w*.27*sin(t*pi/12), y, z+h*(.62+.24*t/12)) for t in range(13)], 9, m)
    panel('Etykieta', (x-w*.36, y-g/2-1.5, z+h*.16, x+w*.36, y-g/2+2, z+h*.56), 'tk_biala', 1)
    napis(tekst, x, y-g/2-2.2, z+h*.4, 15)


def napis(t, x, y, z, size, m='epdm'):
    ob = label(t, x, y, z, size, m)
    ob.rotation_euler = (pi/2, 0, 0)
    return ob


def stacja(x, y, z):
    """Stacja parowa 400 × 220, długim bokiem do okna, żelazko dziobem w lewo."""
    def ring(zz, fx, fy, dx=0):
        return [(x+dx+u*200*fx, y+v*108*fy, z+zz) for i in range(72) for u, v in [rounded(i*pi/36, .42)]]
    loft('Podstawa stacji', [ring(0, .9, .88), ring(8, .97, .96), ring(60, 1, 1), ring(112, .97, .96), ring(128, .88, .84)], 'osprzet', cap=True)
    loft('Zbiornik', [[(px+74, py, pz) for px, py, pz in ring(zz, fx, fy)] for zz, fx, fy in ((26, .60, 1.012), (100, .60, 1.012))], 'woda_zb', cap=True)
    loft('Odstawka', [ring(124, .72, .72, -20), ring(134, .74, .74, -20), ring(138, .70, .70, -20)], 'stal_c', cap=True)
    walec('Pokrętło', (x-150, z+64), 19, y-114, y-104, C['stal'], 'y', 40)
    # Żelazko: stopa, korpus i zamknięty uchwyt.
    zb = z+139
    def but(zz, f, dx=0):
        out = []
        for i in range(64):
            t = i*pi/32
            u, v = cos(t), sin(t)
            out.append((x-24+dx+118*f*u, y+54*f*v*(1-.48*max(0, -u)**1.6), zb+zz))
        return out
    loft('Stopa', [but(0, 1), but(6, 1), but(10, .97)], 'stal', cap=True)
    loft('Korpus', [but(10, .98), but(34, .9, 4), but(56, .66, 14), but(66, .5, 20)], 'szalwia', cap=True)
    curve('Uchwyt żelazka', [(x-24+70*cos(t), y, zb+72+58*sin(t)) for t in (j*pi/18 for j in range(19))]+[(x-94, y, zb+50)], 13, 'osprzet')
    miekka('Wąż pary', [(x+40, y, zb+62), (x+92, y+26, zb+58), (x+150, y+62, zb+14), (x+186, y+70, z+74), (x+188, y+30, z+44)], 6, 'osprzet')


def naroznik():
    p = K['polki_ks1']
    x0, y0, _, x1, y1, h = ST['osłona KS1']
    panel('Osłona KS1', (x0, y0, 0, x1-1, y1, h), 'kaszmir', 2)
    r = p['rewizja_ks1']
    panel('Drzwiczki rewizji KS1', (r[0], y0-3, r[2], r[1], y0+6, r[3]), 'korpus', 1)
    walec('Zamek rewizji', (r[1]-22, (r[2]+r[3])/2), 7, y0-5, y0-2, C['stal'], 'y', 24)
    xa, xb = p['x']
    g, gr, q = p['glebokosc'], p['grubosc'], p['szersza']
    for z in p['poziomy']:
        pts = [(xa+1, N), (xa+1, N-g), (xb, N-g), (xb, N)]
        if z == q['z']:
            pts = [(xa+1, N), (xa+1, N-g), (q['x0'], N-g), (q['x0'], N-q['glebokosc']), (xb, N-q['glebokosc']), (xb, N)]
        plyta('Półka KS1', pts, z, z+gr, 'dab_blat')
    z1, z2, z3, z4 = (z+gr+1 for z in p['poziomy'])
    if not RAZEM:
        stacja(xb-212, N-128, z1)
    przed = set(bpy.data.objects)
    sloik(xa+95, N-92, z1)
    # Pojemniki odwrócone przodem do wejścia.
    pojemnik(0, 0, z2, 78, 138, 190)
    obrot(przed, (0, 0), 0)
    przenies(przed, 'Pojemnik Obszycie Zapas Uchwyt', xa+160, N-92)
    for i, (w, hh, m, t) in enumerate([(138, 305, 'but_biala', 'KOLOR'), (138, 305, 'but_ziel', 'BIAŁE'), (112, 262, 'but_bursz', 'PLAMY'), (104, 272, 'but_biala', 'PŁUKANIE')]):
        kanister(xa+82+(0, 150, 288, 408)[i], N-88, z3, hh, w, 108, m, t)
    for j in range(3):
        butelka(xa+365+j*76, N-90, z2, 200-j*10, ('but_bursz', 'but_biala', 'but_ziel')[j], ('LINEN', 'WOOL', 'SOFT')[j])
    for x in (xa+165, xb-165):
        splot(x, N-92, z4, 138, 74, 150)


def przenies(przed, nazwy, x, y):
    """Obrót o -90° i przesunięcie nowych obiektów o podanych nazwach."""
    from mathutils import Matrix
    bpy.context.view_layer.update()
    M = Matrix.Translation(Vector((x, y, 0))*MM)@Matrix.Rotation(-pi/2, 4, 'Z')
    for o in set(bpy.data.objects)-przed:
        if any(o.name.startswith(n) for n in nazwy.split()) and o.parent is None:
            o.matrix_world = M@o.matrix_world


def butelka(x, y, z, h, m, t):
    przed = set(bpy.data.objects)
    bottle(0, 0, z, h, m, t)
    przenies(przed, f'Dozownik Zakretka Etykieta {t}', x, y)


# --------------------------------------------------------------- deska klasyczna
def deska(_):
    otw = RAZEM
    k = K['deska']
    L, B = k['blat']
    if otw:
        x0, _, _, x1, _, _ = D.deska_otwarta
        P = lambda u, v, w: ((x0+x1)/2+v, k['y'][0]+u, k['gora']+w)
    else:
        a = ST['deska na wieszaku']
        P = lambda u, v, w: (a[0]+16-w, (a[1]+a[4])/2+v, a[5]-u)
    rings = []
    for j in range(91):
        f = j/90
        half = B/2*(.34+.66*min(1, f/.40)**.75)*min(1, (f/.035+.02)**.42, ((1-f)/.025+.02)**.4)
        rings.append([P(f*L, u*half, -17+v*16) for i in range(48) for u, v in [rounded(i*pi/24, .42)]])
    loft('Pokrowiec deski', rings, 'tk_bez', cap=True)
    for idx in (0, 24):
        curve('Wypustka', [r[idx] for r in rings], 2.2, 'lamowka')
    rur = lambda n, p, q, r=11, m='osprzet': rod(n, P(*p), P(*q), r, m)
    stopy = []
    if otw:
        for v in (-150, 150):
            rur('Noga', (1040, v, -45), (270, v, -885))
        for v in (-62, 62):
            rur('Noga', (400, v, -45), (1050, v, -885))
        stopy = [(270, 205, -886), (1050, 170, -886)]
    else:
        for v in (-150, 150):
            rur('Noga', (330, v, -48), (1560, v, -48))
        for v in (-62, 62):
            rur('Noga', (420, v, -66), (1360, v, -66))
        stopy = [(1560, 205, -48), (1360, 120, -66)]
    for u, v, w in stopy:
        rur('Stopa deski', (u, -v, w), (u, v, w), 12)
        for q in (-v, v):
            rur('Nakładka', (u, q-18, w), (u, q+18, w), 14, 'epdm')
    # Podstawa na stację parową.
    if otw:
        w = -14
        for a0, b0 in (((1235, -112, w), (1530, -112, w)), ((1235, 112, w), (1530, 112, w)), ((1530, -112, w), (1530, 112, w))):
            rur('Podstawa stacji', a0, b0, 6, 'stal')
        for j in range(7):
            rur('Podstawa stacji', (1262+j*38, -110, w), (1262+j*38, 110, w), 3, 'stal')
        x, y, z = P(1385, 0, w+8)
        stacja_na_desce(x, y, z)
        for j, col in enumerate(('tk_biala', 'szalwia')):
            px, py, pz = P(820, -20, 2)
            linen(px, py, pz+51*j, 300, 260, col, 9+j)
    else:
        a = ST['deska na wieszaku']
        yc = (a[1]+a[4])/2
        panel('Wieszak', (E-20, yc-92, a[5]-150, E, yc+92, a[5]+60), 'osprzet', 5)
        for v in (-48, 48):
            rod('Hak', (E-10, yc+v, a[5]-40), (E-76, yc+v, a[5]-40), 7, 'stal')
            rod('Hak', (E-76, yc+v, a[5]-40), (E-80, yc+v, a[5]-8), 7, 'stal')


def stacja_na_desce(x, y, z):
    przed = set(bpy.data.objects)
    stacja(0, 0, z)
    bpy.context.view_layer.update()
    from mathutils import Matrix
    M = Matrix.Translation(Vector((x, y, 0))*MM)@Matrix.Rotation(pi/2, 4, 'Z')
    for o in set(bpy.data.objects)-przed:
        if o.parent is None:
            o.matrix_world = M@o.matrix_world
    # Przewód przy ścianie do GN6, poza przejściem.
    g = D.PUNKTY_EL['GN6']
    miekka('Przewód stacji', [(x+100, y+120, z+30), (E-110, y+90, z-90), (E-70, g['y']+60, 640), (E-40, g['y']+38, 860), (E-34, g['y']+35, g['z'])], 3.6, 'epdm')
    walec('Wtyczka', (g['y']+35, g['z']), 17, E-44, E-10, C['epdm'], 'x')


# --------------------------------------------------------------- światło
def swiatlo(day, mode):
    przed = set(bpy.data.objects)
    ORYG(day, mode)
    for o in set(bpy.data.objects)-przed:
        if o.name.startswith('Pr-LED'):
            bpy.data.objects.remove(o)
    cb, q = D.f['wiszaca'], ST['półka nad suszarkami']
    for n, x, y, z, dl, moc in (('LED blat', W+cb['glebokosc']-48, sum(cb['y'])/2, cb['z'][0]-12, 600, 1.9),
                                ('LED suszenie', q[3]-38, (q[1]+q[4])/2, q[2]-12, 560, 1.7)):
        ld = bpy.data.lights.new(n, 'AREA')
        ld.shape, ld.size, ld.size_y = 'RECTANGLE', dl*MM, 24*MM
        ld.color, ld.energy = mat.temp(3200), moc*(1 if day else 2.2)
        ob = bpy.data.objects.new(n, ld)
        bpy.context.collection.objects.link(ob)
        ob.location = Vector((x, y, z))*MM
        ob.rotation_euler = (0, 0, pi/2)


ORYG = w6.lighting
RAZEM = False     # kadr h: obie suszarki i deska rozłożone


def agd(mode):
    slupek(mode)
    strefa_suszenia(mode)
    naroznik()


w6.agd, w6.blat, w6.deska, w6.lighting = agd, blat, deska, swiatlo

# Kadry a i b mają kamery W6, żeby porównanie rewizji było uczciwe.
w6.KADRY = {
    'a': ('Wejscie', (13361, -8245, 1440), (12455, -5900, 1240), 19, 'dzien', 'wejscie', .41, .83),
    'b': ('Zabudowa', (14480, -6610, 1400), (11900, -6610, 1400), 19.6, 'dzien', 'przekroj', .48, 1.31),
    'h': ('Suszenie_i_prasowanie', (14550, -5740, 1560), (11900, -5740, 1400), 26, 'dzien', 'przekroj', .44, 1.2),
}


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    for key in args[0]:
        RAZEM = key == 'h'
        w6.render(key, int(args[1]), int(args[2]))
        src = OUT/args[1]/f'W6_{key}_{w6.KADRY[key][0]}.png'
        os.replace(src, src.with_name('W7'+src.name[2:]))
