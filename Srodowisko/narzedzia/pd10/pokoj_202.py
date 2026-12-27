"""Wyposażenie 2.02 dla nastolatki — pracownia artystyczna w odcieniach fioletu i lawendy:
kolory, płat tapety kotkowej oraz rekwizyty plastyczne i kącika chillout do wizualizacji. Mm, osie budynku, h od posadzki."""
import math
import numpy as np
from bagnowka.ksztalt import Czesc, pudlo, walec, walec_x, walec_y, wyciag, rura, toczony, poducha, rotm

PALETA = dict(
    akcent2='866a9e',       # wrzosowo-ametystowy akcent główny (narzuta, fotel, dywan)
    tapicer2='9a82b0',      # miękki fioletowo-wrzosowy welur/bouclé (oparcia D10/D11, siedzisko D12)
    fiolet_c='583d70',      # głęboka śliwka (poducha D13, poduszki dekoracyjne, suknie, teczki)
    lawenda='c4b3d6',       # pastelowa lawenda (poduszki, swetry, szkicownik, doniczka)
    lila_j='e6dff0',        # jasny liliowy krem (poduszki, tło obrazków)
    wrzos='a87ba8',         # ciepły wrzos-malina (sukienka, akcenty plastyczne)
    krem_2='f4f0eb',        # ciepły krem (poduszka, blejtram, pled)
    fronty2='f2f0ee',       # ciepły biały mat (fronty szafy D02, szuflad D04, szafki D07)
    front_j2='ebe8ee',      # jasne wnętrze korpusu szafy D02
    dab_j2='cdae86',        # jasny dąb zgodny z podłogą (łóżko, blaty, półka)
    uchwyt_2='bfa16c',      # szczotkowany szampański mosiądz (uchwyty)
    fotel2='868990',        # szara tkanina fotela obrotowego D08
    art_turk='679a9e',      # akwarela / kredka turkusowa
    art_zl='ddb052',        # akwarela / złoty księżyc na płótnie
    art_roz='cb7c98',       # akwarela / róż pudrowy
    art_ziel='6a9272',      # zieleń rośliny / akwarela
)


def razem(cc, nazwa='art'):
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


def sztaluga(cx, cy, z0, kat_deg=165):
    """Stołowa drewniana sztaluga A-frame z malowanym płótnem (fioletowy zachód z kotkiem i księżycem)."""
    loc = []
    # Dwie przednie nogi pochylone lekko w tył + półeczka + tylna podpora
    loc.append(rura([(-115, -18, 0), (-14, 52, 420)], 7.5, 'dab_j2'))
    loc.append(rura([(115, -18, 0), (14, 52, 420)], 7.5, 'dab_j2'))
    loc.append(rura([(0, 155, 0), (0, 52, 405)], 7.0, 'dab_j2'))
    loc.append(pudlo(-135, 135, -34, 8, 86, 102, 'dab_j2', r=2))
    loc.append(pudlo(-135, 135, -34, -22, 102, 118, 'dab_j2', r=1))
    # Blejtram / płótno oparte pod kątem ~13°
    k = math.radians(-13)
    R = np.array(rotm('x', -13))
    c_lok = []
    # Rama blejtramu i namalowany fioletowy pejzaż nocny z księżycem i sylwetką kota
    c_lok.append(pudlo(-128, 128, 0, 16, 0, 315, 'krem_2', r=2))
    c_lok.append(pudlo(-124, 124, -2, 0, 4, 311, 'lawenda', r=0))          # górne niebo
    c_lok.append(pudlo(-124, 124, -2.5, -1, 4, 195, 'akcent2', r=0))       # środkowe pasmo
    c_lok.append(pudlo(-124, 124, -3, -1.5, 4, 105, 'fiolet_c', r=0))      # ciemne wzgórze
    c_lok.append(pudlo(-124, 124, -2.8, -1.2, 195, 250, 'wrzos', r=0))     # zorza
    # Księżyc na płótnie
    c_lok.append(walec_y(46, 255, -4, -1.5, 24, 'art_zl', n=24))
    # Mała sylwetka siedzącego kota na wzgórzu
    c_lok.append(walec_y(-28, 118, -4.2, -1.8, 22, 'oko' if False else 'grafit', n=20))
    c_lok.append(walec_y(-28, 152, -4.2, -1.8, 14, 'grafit', n=18))
    for q in c_lok:
        loc.append(q.T(R, [0, -18, 102]))
    Rz = np.array(rotm('z', kat_deg))
    return [q.T(Rz, [cx, cy, z0]) for q in loc]


def szkicownik(cx, cy, z0, kat_deg=12):
    """Otwarty szkicownik A3 na blacie ze szkicem akwarelowym i ołówkiem obok."""
    loc = []
    # Okładka i dwie rozłożone strony
    loc.append(pudlo(-225, 225, -155, 155, 0, 6, 'fiolet_c', r=1))
    loc.append(pudlo(-218, -3, -148, 148, 6, 13, 'krem_2', r=1))
    loc.append(pudlo(3, 218, -148, 148, 6, 13, 'krem_2', r=1))
    # Plamy akwareli na prawej stronie
    loc.append(pudlo(32, 185, -105, 105, 13, 14.2, 'lila_j', r=0))
    loc.append(walec(95, 18, 13, 14.8, 48, 'lawenda', n=24))
    loc.append(walec(125, -28, 13, 15.2, 34, 'wrzos', n=24))
    loc.append(walec(72, -32, 13, 15.0, 26, 'art_turk', n=20))
    # Ołówek leżący po skosie
    loc.append(rura([(-175, -80, 17), (-25, 45, 17)], 3.8, 'art_zl'))
    Rz = np.array(rotm('z', kat_deg))
    return [q.T(Rz, [cx, cy, z0]) for q in loc]


def paleta_farb(cx, cy, z0, kat_deg=-18):
    """Paleta akwarelowa z 10 kostkami kolorów i 2 pędzlami obok."""
    loc = []
    loc.append(pudlo(-95, 95, -55, 55, 0, 12, 'biel', r=6))
    kolory = ['fiolet_c', 'akcent2', 'lawenda', 'wrzos', 'art_roz', 'art_turk', 'art_ziel', 'art_zl', 'glina', 'grafit']
    for idx, km in enumerate(kolory):
        ix, iy = idx % 5, idx // 5
        x0 = -76 + ix * 34
        y0 = -34 + iy * 38
        loc.append(pudlo(x0, x0 + 26, y0, y0 + 26, 10, 15, km, r=2))
    # Pędzelki przy palecie
    loc.append(rura([(-110, -78, 5), (95, -66, 5)], 3.2, 'dab_j2'))
    loc.append(rura([(95, -66, 5), (125, -64, 5)], 4.0, 'fiolet_c'))
    Rz = np.array(rotm('z', kat_deg))
    return [q.T(Rz, [cx, cy, z0]) for q in loc]


def sloik_pedzli(cx, cy, z0, kol_kubka='lawenda', typ='pedzle'):
    """Ceramiczny kubek pełen pędzli albo kredek i markerów artystycznych."""
    o = []
    o.append(toczony(cx, cy, [(0, z0), (38, z0), (44, z0 + 105), (38, z0 + 108), (35, z0 + 12), (0, z0 + 12)], kol_kubka, n=28))
    pal_k = ['fiolet_c', 'akcent2', 'art_roz', 'art_turk', 'art_zl', 'wrzos', 'art_ziel', 'lawenda'] if typ == 'kredki' else ['dab_j2', 'fiolet_c', 'biel', 'akcent2', 'art_roz', 'dab_j2']
    for j in range(11):
        ang = j * 2.35
        rr = 14 + (j % 3) * 7
        x1, y1 = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        x2, y2 = cx + (rr + 18) * math.cos(ang), cy + (rr + 18) * math.sin(ang)
        h_top = z0 + (175 + (j % 4) * 14 if typ == 'kredki' else 210 + (j % 4) * 18)
        o.append(rura([(x1, y1, z0 + 14), (x2, y2, h_top)], 3.5 if typ == 'kredki' else 3.2, pal_k[j % len(pal_k)]))
        if typ == 'pedzle':
            o.append(rura([(x2, y2, h_top), (x2 + 2 * math.cos(ang), y2 + 2 * math.sin(ang), h_top + 18)], 4.5, 'uchwyt_2'))
            o.append(rura([(x2 + 2 * math.cos(ang), y2 + 2 * math.sin(ang), h_top + 18), (x2 + 4 * math.cos(ang), y2 + 4 * math.sin(ang), h_top + 36)], 3.8, 'grafit'))
    return o


def roslinka_mala(cx, cy, z0, kol_don='lawenda', sk=1.0):
    """Mała roślinka doniczkowa (np. zwisający bluszcz / peperomia) w lawendowej doniczce."""
    o = []
    o.append(toczony(cx, cy, [(0, z0), (42 * sk, z0), (54 * sk, z0 + 96 * sk), (47 * sk, z0 + 98 * sk), (0, z0 + 90 * sk)], kol_don, n=28))
    o.append(walec(cx, cy, z0 + 82 * sk, z0 + 92 * sk, 44 * sk, 'grafit', n=20))
    for j in range(10):
        ang = j * 2.399
        rr = (42 + (j % 3) * 20) * sk
        dz = (135 + (j % 4) * 18) * sk
        lx, ly = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        o.append(rura([(cx, cy, z0 + 88 * sk), (lx, ly, z0 + dz)], 2.2 * sk, 'art_ziel'))
        o.append(poducha(lx - 18 * sk, lx + 18 * sk, ly - 12 * sk, ly + 12 * sk, z0 + dz - 3 * sk, z0 + dz + 4 * sk, 'art_ziel', r=8 * sk, puch=2))
    return o


def figurka_kota(cx, cy, z0, kat_deg=90, kol='krem_2', sk=1.0):
    """Mała minimalistyczna ceramiczna figurka siedzącego kota na półkę lub szafkę."""
    loc = []
    loc.append(toczony(0, 0, [(0, 0), (26 * sk, 0), (30 * sk, 38 * sk), (22 * sk, 95 * sk), (15 * sk, 118 * sk), (0, 122 * sk)], kol, n=24))
    loc.append(toczony(0, 0, [(0, 114 * sk), (21 * sk, 124 * sk), (22 * sk, 146 * sk), (14 * sk, 162 * sk), (0, 165 * sk)], kol, n=24))
    # Dwa szpiczaste uszka
    for sx in (-12 * sk, 12 * sk):
        loc.append(pudlo(sx - 5 * sk, sx + 5 * sk, -4 * sk, 4 * sk, 154 * sk, 180 * sk, kol, r=2))
    # Ogon zawinięty wokół podstawy
    loc.append(rura([(0, -24 * sk, 12 * sk), (28 * sk, -16 * sk, 16 * sk), (30 * sk, 16 * sk, 28 * sk)], 5.5 * sk, kol))
    Rz = np.array(rotm('z', kat_deg))
    return [q.T(Rz, [cx, cy, z0]) for q in loc]


def oprawiony_obrazek(x_sciana, cy, z0, szer, wys, kol_tla, kol_mot, strona='W'):
    """Oprawiony mały wydruk/akwarela oparty na półce nad biurkiem (x_sciana = 2800, patrzy na +X)."""
    dx = 1 if strona == 'W' else -1
    o = []
    # Cienka dębowa ramka + passe-partout + barwny motyw akwarelowy
    o.append(pudlo(x_sciana, x_sciana + 16 * dx if dx > 0 else x_sciana, cy - szer / 2, cy + szer / 2, z0, z0 + wys, 'dab_j2', r=1))
    x_f = x_sciana + 16 if dx > 0 else x_sciana - 16
    o.append(pudlo(x_f, x_f + 2 * dx, cy - szer / 2 + 12, cy + szer / 2 - 12, z0 + 12, z0 + wys - 12, 'krem_2', r=0))
    o.append(pudlo(x_f + 2 * dx, x_f + 3.5 * dx, cy - szer / 2 + 34, cy + szer / 2 - 34, z0 + 38, z0 + wys - 38, kol_tla, r=0))
    o.append(walec_x(cy, z0 + wys * 0.52, min(x_f + 3.5 * dx, x_f + 5 * dx), max(x_f + 3.5 * dx, x_f + 5 * dx), min(szer, wys) * 0.20, kol_mot, n=24))
    return o


def pracownia():
    """Komplet rekwizytów pracowni artystycznej (na D04, D05, D03, półce ściennej i stoliku w kąciku chillout)."""
    o = []
    # 1. Blat D04 (x = 3540..5170, y = -5170..-4650, z = 740): centrum twórcze!
    # Sztaluga stołowa z malowanym fioletowym obrazem (frontem w stronę pokoju)
    o += sztaluga(4420, -4900, 740, kat_deg=-16)
    # Otwarty szkicownik A3 na lewej części blatu D04
    o += szkicownik(3870, -4940, 740, kat_deg=8)
    # Paleta farb akwarelowych + kubek z wodą + 2 słoiki z pędzlami i markerami
    o += paleta_farb(4190, -5040, 740, kat_deg=-14)
    o += sloik_pedzli(4720, -4860, 740, 'lawenda', 'pedzle')
    o += sloik_pedzli(4845, -4925, 740, 'fiolet_c', 'kredki')
    # Kubek ceramiczny z wodą do akwareli
    o.append(toczony(4650, -5030, [(0, 740), (34, 740), (38, 835), (34, 838), (31, 750), (0, 750)], 'krem_2', n=24))
    # Stos kolorowych teczek A3 i szkicowników po prawej stronie D04 (x = 4930..5140)
    for j, (kol, dx) in enumerate([('fiolet_c', 0), ('lawenda', 6), ('wrzos', -5), ('krem_2', 4)]):
        o.append(pudlo(4920 + dx, 5145 + dx, -5120, -4780, 740 + j * 18, 756 + j * 18, kol, r=2))
    # Dwa zapasowe płótna oparte lekko w rogu narożnika D05 (x = 2840..3300, y = -4760..-4680)
    o.append(pudlo(2920, 3360, -4735, -4712, 740, 1080, 'krem_2', r=2))
    o.append(pudlo(2960, 3320, -4740, -4735, 765, 1055, 'lila_j', r=0))
    o.append(pudlo(2980, 3300, -4742, -4740, 780, 910, 'akcent2', r=0))
    o.append(pudlo(2850, 3190, -4770, -4750, 740, 1005, 'krem_2', r=2))
    o.append(pudlo(2870, 3170, -4774, -4770, 760, 985, 'lawenda', r=0))

    # 2. Półka galeryjna nad biurkiem D03 (x = 2800..2990, y = -6660..-5310, z = 1374):
    # trzy oprawione ilustracje w fioletach, roślinka i ceramiczny kotek
    o += oprawiony_obrazek(2808, -6420, 1374, 240, 310, 'lila_j', 'fiolet_c', 'W')
    o += oprawiony_obrazek(2808, -6120, 1374, 210, 270, 'lawenda', 'art_zl', 'W')
    o += oprawiony_obrazek(2808, -5830, 1374, 230, 295, 'wrzos', 'krem_2', 'W')
    o += roslinka_mala(2905, -5540, 1374, 'lawenda', sk=1.05)
    o += figurka_kota(2905, -6595, 1374, kat_deg=72, kol='fiolet_c', sk=0.92)
    # Kilka albumów malarskich na półce
    for j, km in enumerate(['fiolet_c', 'krem_2', 'akcent2', 'lawenda']):
        o.append(pudlo(2825, 2965, -5430 + j * 24, -5409 + j * 24, 1374, 1580 + (j % 3) * 22, km, r=2))

    # 3. Tablet graficzny + rysik na blacie biurka D03 (przed monitorem, po prawej stronie klawiatury)
    o.append(pudlo(3140, 3360, -5620, -5340, 740, 750, 'grafit', r=4))
    o.append(pudlo(3165, 3340, -5595, -5365, 750, 751.5, 'antracyt', r=2))
    o.append(rura([(3375, -5580, 746), (3390, -5420, 746)], 4, 'fiolet_c'))

    # 4. Mały ceramiczny kotek na szafce nocnej D07 (x = 7305..7655, y = -6560..-6200, z = 450)
    o += figurka_kota(7390, -6480, 450, kat_deg=-115, kol='krem_2', sk=0.72)

    return razem(o, 'art')


def tapeta(H):
    """Płat ściany wschodniej 2.02 (x = 7665) przycięty do połaci, licem 2 mm przed tynkiem."""
    from shapely.geometry import Polygon
    ys = np.linspace(-8304, -4619, 80)
    return [wyciag(Polygon([(-8304, 0), (-4619, 0), *[(y, H(7660, y, 2) - 1) for y in ys[::-1]]]), 7663.4, 7665.4, 'TAPETA202', 'yz')]
