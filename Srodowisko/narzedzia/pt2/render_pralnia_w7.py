"""Blender 5.2 • pralnia W7. Najpierw pralnia_w7_wiz.py w Pythonie projektu.
blender -b --factory-startup --python-exit-code 1 -P render_pralnia_w7.py -- abcdefghij 1920 140

Materiały, powłoka pokoju, szafa RPral, kosze i korpusy AGD pochodzą z render_pralnia_w6.py bez zmian."""
from math import cos, pi, sin, tanh
from pathlib import Path
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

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

# Stan ruchomych elementów w każdym kadrze. Geometria stała jest zawsze ta sama.
DOM = dict(suszarki=False, deska='stoi', klapa=False, drzwi=False, wysuw=False, technika=False, kosze=(0, 1, 2, 3), wyjety=None)
STAN = {
    'a': {}, 'b': {},
    'c': dict(klapa=True, wyjety=2),
    'd': dict(drzwi=True),
    'e': dict(suszarki=True),
    'f': {},
    'g': dict(deska='otwarta'),
    'h': dict(suszarki=True, deska='otwarta'),
    'i': dict(wysuw=True, kosze=(0, 1, 2)),
    'j': dict(technika=True, kosze=()),
}
T = dict(DOM)


def ustaw(przed, x, y, kat):
    """Obrót nowych obiektów wokół początku układu i przesunięcie."""
    bpy.context.view_layer.update()
    M = Matrix.Translation(Vector((x, y, 0))*MM)@Matrix.Rotation(kat, 4, 'Z')
    for o in set(bpy.data.objects)-przed:
        if o.parent is None:
            o.matrix_world = M@o.matrix_world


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
def otworz_drzwi(n, nowe, c, yc, zp):
    """Pralka otwiera się w lewo, suszarka w prawo, odchylone o 105°."""
    znak = -1 if n == 'pralka' else 1
    ruchome = {o for o in nowe if o.name.startswith(('Rant', 'Obręcz', 'Szkło'))}
    zaw = (c+14, yc+znak*240)
    obrot(set(bpy.data.objects)-ruchome, zaw, znak*105)
    panel('Zawias drzwi', (c-2, zaw[1]-12, zp+315, c+16, zaw[1]+12, zp+415), 'stal')
    loft('Kołnierz bębna', [[(c+q, yc+rr*cos(t*pi/48), zp+365+rr*sin(t*pi/48)) for t in range(96)]
                            for rr, q in ((213, 1), (206, 6), (186, 4), (181, -12))], 'guma_beben')
    for j in range(3):
        mat.sterta_ubran('Pranie w bębnie', c-118, yc+(j-1)*62, zp+222+j*9, 66, 78, 92+14*j,
                         C[('tk_biala', 'szalwia', 'tk_bez')[(j+(znak > 0)) % 3]], j+3)


def slupek():
    s = K['slupek']
    x0, y0, _, lico, nl, _ = ST['lewy bok']
    np, yp = ST['prawy bok'][1], ST['prawy bok'][4]
    H = D.H
    sz, bl, pk = s['szafka'], s['blenda'], K['przylacze']['przepust']
    panel('Lewy bok słupka', (x0, y0, 0, lico, nl, H))
    for a in (y0-1.5, nl+.3):
        walec('Przepust', (x0+52, pk[0]), pk[1]/2-8, a, a+1.2, C['epdm'], 'y', 40)
    if not T['wysuw']:
        panel('Prawy bok zdejmowany', (x0+2, np, 4, lico, yp, sz['spod']-2))
    panel('Bok szafki górnej', (x0, np, sz['spod'], lico, yp, H))
    r = K['rama']
    dx, dz = (r['wysuw'], r['plyta'][2]+r['mata']+r['podnies']) if T['wysuw'] else (0, 0)
    if dx:
        # Węże z zapasem, wtyczki wyjęte z gniazd.
        _, a, b, _, d, _, _ = D.slupek[0]
        yc, g = (b+d)/2, (x0+52, nl+6, pk[0])
        miekka('Wąż wody', [g, (g[0]+60, nl+70, 560), (a+dx-190, yc+120, 470), (a+dx-70, yc+168, 600), (a+dx-28, yc+170, 690)], 8, 'osprzet')
        miekka('Wąż odpływu', [(g[0]-16, g[1], g[2]+10), (g[0]+40, nl+90, 780), (a+dx-230, yc-110, 700), (a+dx-80, yc-150, 560), (a+dx-24, yc-150, 650)], 11, 'din_kanal')
    for n, a, b, c, d, h, zp in D.slupek:
        przed = set(bpy.data.objects)
        w6.maszyna(n, a+dx, b, c+dx, d, h, zp+dz)
        if T['drzwi']:
            otworz_drzwi(n, set(bpy.data.objects)-przed, c, (b+d)/2, zp)
    q = [v+dx if i in (0, 3) else v+dz if i in (2, 5) else v for i, v in enumerate(ST['łącznik'])]
    mid = (nl+np)/2
    ws = 330 if T['drzwi'] else 0
    panel('Łącznik', (q[0], q[1], q[2], q[3]+1, q[4], q[5]+15), 'agd_biel', 2)
    panel('Wysuwana półka', (q[0]+20+ws, q[1]+14, q[2]+9, q[3]+6+ws, q[4]-14, q[2]+31), 'osprzet', 2)
    panel('Podchwyt półki', (q[3]+4+ws, mid-70, q[2]+9, q[3]+7+ws, mid+70, q[2]+16), 'stal_c', .5)
    if ws:
        for y in (q[1]+10, q[4]-22):
            panel('Prowadnica półki', (q[3]-40, y, q[2]+10, q[3]+ws-30, y+12, q[2]+28), 'stal', 1)
        pojemnik(q[3]+186, mid, q[2]+32, 128, 168, 142)
    panel('Blenda', (lico-19, nl+2, bl['spod'], lico, np-2, bl['gora']))
    for j in range(5):
        z = bl['spod']+25+j*14
        panel('Szczelina', (lico, nl+70, z, lico+1, np-70, z+5), 'stal_c', .4)
    panel('Wieniec dolny', (x0+s['odpowietrzenie_tyl'], nl, sz['spod'], lico-20, np, sz['spod']+18))
    for a, b, sign in ((nl+2, mid-1.5, 1), (mid+1.5, np-2, -1)):
        panel('Front szafki', (lico-19, a, sz['spod']+2, lico, b, H-3))
        uchwyt(lico, mid-sign*27, sz['spod']+48, sz['spod']+172)
    panel('Tło szafki', (lico-30, nl, sz['spod']+18, lico-22, np, H-2), 'stal_c', 0)
    if T['wysuw']:
        rama(dx, mid, lico)


def rama(dx, yc, lico):
    """Rama RS-1 w położeniu serwisowym, koncepcja."""
    r = K['rama']
    (pw, pl, pt), up = r['plyta'], r['podnies']+r['mata']
    czolo = lico+dx
    panel('Płyta RS-1', (czolo-pl, yc-pw/2, up, czolo, yc+pw/2, up+pt), 'stal_c', 1)
    przod = czolo+25
    tyl = przod-r['rozstaw_kol'][0]
    for x in (przod, tyl):
        for s in (-1, 1):
            y = yc+s*r['rozstaw_kol'][1]/2
            walec('Koło', (x, 25), 25, y-12, y+12, C['guma_beben'], 'y', 40)
            walec('Piasta', (x, 25), 9, y-15, y+15, C['stal'], 'y', 24)
            for e in (-19, 15):
                panel('Widelec', (x-12, y+e, 14, x+12, y+e+4, 60), 'stal', 1)
            panel('Wspornik', (x-28, y-21, 57, x+20, y+21, 63), 'stal', 1)
            u = czolo-2 if x == przod else czolo-pl+2
            panel('Ucho', (u-3, y-21, up, u+3, y+21, 60), 'stal', 1)
    for s in (-1, 1):
        y = yc+s*(r['rozstaw_kol'][1]/2-46)
        rod('Wałek napędu', (tyl, y, 31), (przod+24, y, 31), 6, 'stal')
        walec('Gniazdo klucza', (y, 31), 11, przod+16, przod+32, C['stal'], 'x', 6)


# --------------------------------------------------------------- blat, zsyp, rozdzielacz i przyłącza
def blat(mode):
    x, a, _, u, b, h = ST['blat']
    panel('Blat dębowy', (x, a, h-32, u, b, h), 'dab_blat', 2)
    panel('Profil', (u-70, a, 828, u-30, b, 868), 'korpus')
    tech = T['technika']
    if tech:
        x0, y0, z0, _, y1, z1 = ST['CO02']
        panel('CO02', (x0, y0, z0, x0+7, y1, z1), 'din_szafa')
        w6.ogrzewanie()
    for n in ('osłona CO02', 'osłona PR1'):
        o = ST[n]
        if tech or (T['wysuw'] and n.endswith('PR1')):
            continue
        panel('Osłona', tuple(o))
        walec('Otwór na palec', ((o[1]+o[4])/2, o[5]-60), 14, o[3], o[3]+.6, C['epdm'], 'x', 32)
    if tech or T['wysuw']:
        przylacza()
    for i, it in enumerate(D.kosze):
        if i in T['kosze']:
            it = list(it)
            if T['wyjety'] == i:
                it[1] += 330
                it[3] += 330
            w6.basket(it, i)
    ch = D.f['zsyp']
    _, l, z, _, r, _ = ST['zsyp']
    d, q = ch['odbiornik'][1], ch['gora']
    panel('Bok zsypu', (x, l, z, x+d-18, l+18, D.H))
    panel('Maskownica', (x+d-18, l, q, x+d, r, D.H))
    panel('Dno', (x, l+18, z, x+d-18, r, z+18), 'korpus')
    c = (l+r)/2
    if T['klapa']:
        panel('Otwarta klapa', (x+d-18, l, q-24, x+d+q-z-20, r-3, q-6))
        for y in (l+21, r-21):
            rod('Podnośnik', (x+d-55, y, q-260), (x+d+215, y, q-27), 6)
        walec('Wylot zsypu', tuple(ch['os']), 152, q-35, q, C['stal'])
        walec('Wnętrze zsypu', tuple(ch['os']), 146, q-36, q-35, C['epdm'])
        for i, col in enumerate(('tk_bez', 'szalwia', 'tk_biala')):
            mat.sterta_ubran('Odbiór', x+242+i*27, c+48-i*44, z+18+i*24, 132, 98, 75+i*15, C[col], i+4)
    else:
        panel('Klapa', (x+d-18, l+2, z+3, x+d, r-2, q-3))
        curve('Uchwyt', [(x+d, c-80, z+52), (x+d+25, c-80, z+52), (x+d+25, c+80, z+52), (x+d, c+80, z+52)], 5, 'braz')
    w6.szafka_otwarta(mode)
    cb = D.f['wiszaca']
    panel('LED nad blatem', (W+cb['glebokosc']-60, cb['y'][0]+25, cb['z'][0]-6, W+cb['glebokosc']-35, cb['y'][1]-25, cb['z'][0]), 'led_pr', 1)
    if T['klapa']:
        for j, (col, n) in enumerate((('tk_biala', 3), ('szalwia', 2), ('tk_bez', 2))):
            for k in range(n):
                linen(x+350+6*(k % 2), a+190+300*j, h+k*51, 262-6*k, 288, col, 3*j+k)
    else:
        for j, m in enumerate(['tk_bez', 'tk_biala', 'szalwia']):
            linen(x+380, a+285, h+j*51, 355, 276, m, j)


def przylacza():
    """Woda, odpływ i gniazda za koszem 4. Woda niżej, gniazda nad półką okapową."""
    q = K['przylacze']
    x, a, z0, _, b, z1 = ST['przyłącze PR1']
    zz, zs = q['zawor_z'], q['syfon_z']
    panel('Płyta przyłączy', (x, a, z0-40, x+6, b, z1), 'osprzet', 1)
    panel('Półka okapowa', (x, a, q['polka_z'], x+150, b, q['polka_z']+8), 'osprzet', 1)
    yz, ys = a+48, b-62
    walec('Rozeta', (yz, zz), 30, x+6, x+14, C['chrom'], 'x', 40)
    walec('Korpus zaworu', (yz, zz), 15, x+10, x+86, C['braz'], 'x', 24)
    walec('Wylot zaworu', (x+74, yz), 13, zz-52, zz, C['braz'], 'z', 24)
    walec('Nakrętka węża', (x+74, yz), 17, zz-76, zz-50, C['osprzet'], 'z', 6)
    panel('Dźwignia zaworu', (x+60, yz-7, zz+16, x+130, yz+7, zz+24), 'rura_pex_c', 2)
    walec('Syfon', (x+74, ys), 34, zs-150, zs-20, C['osprzet'], 'z', 48)
    walec('Kielich', (x+74, ys), 24, zs-22, zs+10, C['osprzet'], 'z', 40)
    for s in (-1, 1):
        rod('Króciec', (x+74, ys+s*8, zs+4), (x+74, ys+s*34, zs+36), 9, 'osprzet')
    walec('Odpływ DN50', (ys, zs-112), 25, x, x+46, C['osprzet'], 'x', 40)
    pr = q['przepust']
    cel = (x+52, b+16, pr[0])
    for k, t, dy in (('GN3', 'PRALKA', -8), ('GN4', 'SUSZARKA', 12)):
        p = D.PUNKTY_EL[k]
        panel('Gniazdo IP44', (x+6, p['y']-42, p['z']-42, x+44, p['y']+42, p['z']+42), 'osprzet', 4)
        label(t, x+45, p['y'], p['z']+33, 9, 'stal_c')
        if not T['wysuw']:
            walec('Wtyczka', (p['y'], p['z']-5), 20, x+44, x+84, C['epdm'], 'x', 32)
            miekka('Przewód AGD', [(x+84, p['y'], p['z']-5), (x+112, p['y']+26, p['z']-32), (x+96, b-18, pr[0]+18), (cel[0]+dy, cel[1], cel[2]+10)], 4, 'epdm')
    miekka('Wąż wody', [(x+74, yz, zz-72), (x+92, yz+30, zz-118), (x+128, yz+82, zz-20), (x+112, b-22, pr[0]-32), (cel[0]+20, cel[1], cel[2]-14)], 8, 'osprzet')
    for s, dz in ((-1, 14), (1, -10)):
        miekka('Wąż odpływu', [(x+74, ys+s*34, zs+34), (x+88, ys+s*40, zs+62), (x+78, b-14, pr[0]-8+dz), (cel[0]-18, cel[1], cel[2]+dz)], 10, 'din_kanal')


# --------------------------------------------------------------- suszarki ścienne i pranie
def suszarka_scienna(d, otwarta):
    s = K['suszarki']
    z, (a, b) = d['z'], d['y']
    L = s['wysieg']-40 if otwarta else s['zwis']-10
    p = (lambda u: (W+32+u, z)) if otwarta else (lambda u: (W+48, z-u))
    for y in (a+9, b-9):
        panel('Płytka ścienna', (W, y-9, z-42, W+14, y+9, z+42), 'osprzet', 2)
        walec('Sworzeń', (W+32 if otwarta else W+40, z), 8, y-9, y+9, C['stal'], 'y', 20)
        panel('Zawias', (W+12, y-6, z-12, W+36, y+6, z+12), 'osprzet', 2)
        (x0, z0), (x1, z1) = p(0), p(L)
        g, v = (0, 9) if otwarta else (7, 0)
        panel('Ramię', (min(x0, x1)-g, y-6, min(z0, z1)-v, max(x0, x1)+g, y+6, max(z0, z1)+v), 'osprzet', 2)
        rod('Podpora', (W+16, y, z-190), (W+32+L*.48, y, z-8) if otwarta else (W+44, y, z-L*.48), 5, 'osprzet')
    prety = [p(18+(L-30)*j/(s['prety']-1)) for j in range(s['prety'])]
    for x, zz in prety:
        rod('Pręt', (x, a+9, zz), (x, b-9, zz), 4.2, 'osprzet')
    return prety


def ubranie(x, z, y0, y1, przod, tyl, kolor, seed):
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
            row.append((x+8.5*tanh(t*18)+(1 if t > 0 else -1)*(fa*.55+4*zw), yy, z+6-zw*dl+5*sin(f*9+seed)*zw))
        rows.append(row)
    n = nv+1
    faces = [(i*n+k, i*n+k+1, (i+1)*n+k+1, (i+1)*n+k) for i in range(nu) for k in range(nv)]
    ob = mesh('Pranie', [v for r in rows for v in r], faces, kolor, 2.2)
    sd = ob.modifiers.new('Gładko', 'SUBSURF')
    sd.levels = sd.render_levels = 1
    for k in (0, nv):
        curve('Szew', [rows[i][k] for i in range(0, nu+1, 2)], 1.2, kolor)


def strefa_suszenia():
    q = ST['półka nad suszarkami']
    panel('Półka nad suszarkami', (q[0], q[1]+1, q[2], q[3], q[4]-1, q[5]), 'dab_blat', 2)
    panel('LED pod półką', (q[3]-50, q[1]+20, q[2]-6, q[3]-25, q[4]-20, q[2]), 'led_pr', 1)
    for y in (q[1]+152, (q[1]+q[4])/2, q[4]-152):
        splot(W+150, y, q[5]+1, 112, 114, 165)
    dol, gora = D.suszarki
    pd, pg = suszarka_scienna(dol, T['suszarki']), suszarka_scienna(gora, T['suszarki'])
    if not T['suszarki']:
        return
    a, b = dol['y']
    g = lambda j, *r: ubranie(pg[j][0], pg[j][1], *r)
    d = lambda j, *r: ubranie(pd[j][0], pd[j][1], *r)
    # Góra: ręczniki i koszulki, dół: poszewki, spodnie i ściereczki. Między warstwami zostają wolne pręty.
    g(0, a+40, b-60, 560, 540, 'tk_biala', 1)
    g(2, a+50, a+390, 610, 590, 'tk_bez', 2.3)
    g(2, a+440, b-40, 420, 400, 'szalwia', 4.1)
    g(5, a+45, a+430, 640, 600, 'tk_biala', 5.2)
    g(5, b-310, b-45, 520, 500, 'szalwia', 3.3)
    g(7, b-330, b-55, 455, 440, 'tk_bez', 6.7)
    d(0, a+35, b-40, 640, 600, 'tk_bez', 2.9)
    d(3, a+40, a+410, 520, 505, 'szalwia', 1.7)
    d(3, b-330, b-40, 690, 660, 'tk_biala', 3.8)
    d(6, a+60, a+500, 590, 560, 'tk_biala', 6.1)
    d(7, b-235, b-40, 360, 345, 'szalwia', .8)


# --------------------------------------------------------------- narożnik KS1
def napis(t, x, y, z, size, m='epdm'):
    ob = label(t, x, y, z, size, m)
    ob.rotation_euler = (pi/2, 0, 0)
    return ob


def kanister(x, y, z, h, w, g, m, tekst):
    """Duża butelka płynu z uchwytem, przodem do -y."""
    def ring(zz, fx, fy, dx=0):
        return [(x+dx+u*w/2*fx, y+v*g/2*fy, z+zz) for i in range(56) for u, v in [rounded(i*pi/28, .5)]]
    loft('Butelka', [ring(0, .9, .88), ring(4, 1, 1), ring(h*.66, 1, 1), ring(h*.76, .93, .95), ring(h*.85, .62, .74, -w*.1), ring(h*.89, .4, .5, -w*.14)], m, cap=True)
    walec('Korek', (x-w*.14, y), w*.2, z+h*.88, z+h, C['epdm' if m != 'but_bursz' else 'osprzet'], seg=40)
    curve('Ucho', [(x+w*.1+w*.27*sin(t*pi/12), y, z+h*(.62+.24*t/12)) for t in range(13)], 9, m)
    panel('Etykieta', (x-w*.36, y-g/2-1.5, z+h*.16, x+w*.36, y-g/2+2, z+h*.56), 'tk_biala', 1)
    napis(tekst, x, y-g/2-2.2, z+h*.4, 15)


def stacja(x, y, z):
    """Stacja parowa 400 × 216, długim bokiem do okna."""
    def ring(zz, fx, fy, dx=0):
        return [(x+dx+u*200*fx, y+v*108*fy, z+zz) for i in range(72) for u, v in [rounded(i*pi/36, .42)]]
    loft('Podstawa stacji', [ring(0, .9, .88), ring(8, .97, .96), ring(60, 1, 1), ring(112, .97, .96), ring(128, .88, .84)], 'osprzet', cap=True)
    panel('Wskaźnik wody', (x+6, y-111, z+36, x+124, y-100, z+92), 'woda_zb', 5)
    loft('Odstawka', [ring(124, .72, .72, -20), ring(134, .74, .74, -20), ring(138, .70, .70, -20)], 'stal_c', cap=True)
    walec('Pokrętło', (x-118, z+64), 19, y-114, y-104, C['stal'], 'y', 40)
    zb = z+139

    def but(zz, f, dx=0):
        out = []
        for i in range(64):
            t = i*pi/32
            u, v = cos(t), sin(t)
            out.append((x-24+dx+118*f*u, y+54*f*v*(1-.48*max(0, -u)**1.6), zb+zz))
        return out
    loft('Stopa', [but(0, 1), but(6, 1), but(10, .97)], 'stal', cap=True)
    loft('Korpus', [but(10, .98), but(34, .9, 4), but(56, .66, 14), but(66, .5, 20)], 'but_ziel', cap=True)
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
    if T['deska'] != 'otwarta':
        stacja(xb-212, N-128, z1)
    sloik(xa+95, N-92, z1)
    przed = set(bpy.data.objects)
    pojemnik(0, 0, z2, 78, 138, 190)
    ustaw(przed, xa+160, N-92, -pi/2)
    for dx, w, hh, m, t in ((82, 138, 305, 'but_biala', 'KOLOR'), (232, 138, 305, 'but_ziel', 'BIAŁE'), (370, 112, 262, 'but_bursz', 'PLAMY'), (490, 104, 272, 'but_biala', 'PŁUKANIE')):
        kanister(xa+dx, N-88, z3, hh, w, 108, m, t)
    for j, (m, t) in enumerate((('but_bursz', 'LINEN'), ('but_biala', 'WOOL'), ('but_ziel', 'SOFT'))):
        przed = set(bpy.data.objects)
        bottle(0, 0, z2, 200-j*10, m, t)
        ustaw(przed, xa+365+j*76, N-90, -pi/2)
    for x in (xa+165, xb-165):
        splot(x, N-92, z4, 138, 74, 150)


# --------------------------------------------------------------- deska klasyczna
def deska(_):
    otw = T['deska'] == 'otwarta'
    k = K['deska']
    L, B = k['blat']
    if otw:
        x0, _, _, x1, _, _ = D.deska_otwarta
        P = lambda u, v, w: ((x0+x1)/2+v, k['y'][0]+u, k['gora']+w)
    else:
        # Złożona, stoi na nogach oparta o ścianę obok okna, bez wieszaka.
        a = ST['deska złożona']
        P = lambda u, v, w: (E-74-72*u/1572-w, (a[1]+a[4])/2+v, 1572-u)
    rings = []
    for j in range(91):
        f = j/90
        half = B/2*(.34+.66*min(1, f/.40)**.75)*min(1, (f/.035+.02)**.42, ((1-f)/.025+.02)**.4)
        rings.append([P(f*L, u*half, -17+v*16) for i in range(48) for u, v in [rounded(i*pi/24, .42)]])
    loft('Pokrowiec deski', rings, 'tk_bez', cap=True)
    for idx in (0, 24):
        curve('Wypustka', [r[idx] for r in rings], 2.2, 'lamowka')
    rur = lambda n, p, q, r=11, m='osprzet': rod(n, P(*p), P(*q), r, m)
    if otw:
        nogi = [(1040, 270, 150, -45, -885), (400, 1050, 62, -45, -885)]
        stopy = [(270, 205, -886), (1050, 170, -886)]
    else:
        nogi = [(330, 1560, 150, -48, -48), (420, 1360, 62, -62, -62)]
        stopy = [(1560, 205, -48), (1360, 120, -62)]
    for u0, u1, v, w0, w1 in nogi:
        for s in (-1, 1):
            rur('Noga', (u0, s*v, w0), (u1, s*v, w1))
    for u, v, w in stopy:
        rur('Stopa deski', (u, -v, w), (u, v, w), 12)
        for q in (-v, v):
            rur('Nakładka', (u, q-18, w), (u, q+18, w), 14, 'epdm')
    if not otw:
        return
    w = -14
    for a0, b0 in (((1235, -112, w), (1530, -112, w)), ((1235, 112, w), (1530, 112, w)), ((1530, -112, w), (1530, 112, w))):
        rur('Podstawa stacji', a0, b0, 6, 'stal')
    for j in range(7):
        rur('Podstawa stacji', (1262+j*38, -110, w), (1262+j*38, 110, w), 3, 'stal')
    x, y, z = P(1385, 0, w+8)
    przed = set(bpy.data.objects)
    stacja(0, 0, z)
    ustaw(przed, x, y, pi/2)
    for j, col in enumerate(('tk_biala', 'szalwia')):
        px, py, pz = P(820, -20, 2)
        linen(px, py, pz+51*j, 300, 260, col, 9+j)
    # Przewód za deską, przy ścianie, do GN6.
    g = D.PUNKTY_EL['GN6']
    miekka('Przewód stacji', [(x+92, y-60, z+34), (E-112, y-150, z-70), (E-62, g['y']+120, 700), (E-42, g['y']+42, 880), (E-36, g['y']+35, g['z'])], 3.6, 'epdm')
    walec('Wtyczka', (g['y']+35, g['z']), 17, E-46, E-10, C['epdm'], 'x')


# --------------------------------------------------------------- światło
def swiatlo(day, mode):
    przed = set(bpy.data.objects)
    ORYG(day, mode)
    for o in set(bpy.data.objects)-przed:
        if o.name.startswith('Pr-LED'):
            bpy.data.objects.remove(o)

    def tasma(n, x, y, z, dl, szer, moc, k=3200):
        ld = bpy.data.lights.new(n, 'AREA')
        ld.shape, ld.size, ld.size_y = 'RECTANGLE', dl*MM, szer*MM
        ld.color, ld.energy = mat.temp(k), moc*(1 if day else 2.2)
        ob = bpy.data.objects.new(n, ld)
        bpy.context.collection.objects.link(ob)
        ob.location = Vector((x, y, z))*MM
        ob.rotation_euler = (0, 0, pi/2)
    cb, q = D.f['wiszaca'], ST['półka nad suszarkami']
    tasma('LED blat', W+cb['glebokosc']-48, sum(cb['y'])/2, cb['z'][0]-12, 600, 24, 1.9)
    tasma('LED suszenie', q[3]-38, (q[1]+q[4])/2, q[2]-12, 760, 24, 1.9)
    if T['wysuw']:
        # Lampa serwisanta we wnęce, poza projektem oświetlenia.
        tasma('Lampa serwisowa', W+330, (ST['lewy bok'][4]+ST['prawy bok'][1])/2, 1700, 300, 300, 4, 3800)
    if T['technika']:
        tasma('Lampa pod blatem', W+420, (ST['blat'][1]+ST['blat'][4])/2, 820, 900, 60, 4.2, 3800)


ORYG = w6.lighting
SZAFA = w6.szafka


def agd(mode):
    slupek()
    strefa_suszenia()
    naroznik()


w6.agd, w6.blat, w6.deska, w6.lighting = agd, blat, deska, swiatlo
w6.szafka = lambda _: SZAFA(T['technika'])

# Kadry a i b mają kamery W6, żeby porównanie rewizji było uczciwe. b, e i h to widoki przekrojowe przez SW11.
w6.KADRY = {
    'a': ('Wejscie', (13361, -8245, 1440), (12455, -5900, 1240), 19, 'dzien', 'wejscie', .41, .83),
    'b': ('Zabudowa', (14480, -6610, 1400), (11900, -6610, 1400), 19.6, 'dzien', 'przekroj', .48, 1.31),
    'c': ('Segregacja_i_zsyp', (13590, -7010, 1500), (12000, -7090, 1190), 19, 'dzien', 'wejscie', .34, 1.05),
    'd': ('Slupek_AGD', (13590, -6900, 1420), (12330, -6215, 1060), 19, 'dzien', 'wejscie', .36, .80),
    'e': ('Suszarki_scienne', (14490, -5560, 1500), (11900, -5560, 1330), 29, 'dzien', 'przekroj', .44, .95),
    'f': ('Polki_KS1', (12900, -6330, 1560), (12270, -4990, 1400), 25, 'dzien', 'wejscie', .36, .82),
    'g': ('Deska', (12590, -7330, 1500), (13190, -5560, 1060), 20, 'dzien', 'prasowanie', .30, .83),
    'h': ('Suszenie_i_prasowanie', (14550, -5690, 1560), (11900, -5690, 1400), 26, 'dzien', 'przekroj', .44, 1.2),
    'i': ('Serwis_slupka', (11985, -5215, 1330), (12360, -6330, 760), 17.5, 'dzien', 'wejscie', .42, .92),
    'j': ('RPral_CO02_i_przylacza', (13590, -7050, 930), (11920, -7370, 1060), 17, 'dzien', 'serwis', .16, 1.1),
}


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    for key in args[0]:
        T.clear()
        T.update(DOM)
        T.update(STAN[key])
        w6.render(key, int(args[1]), int(args[2]))
        src = OUT/args[1]/f'W6_{key}_{w6.KADRY[key][0]}.png'
        os.replace(src, src.with_name('W7'+src.name[2:]))
