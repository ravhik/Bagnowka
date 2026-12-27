"""Autorska kotkowa tapeta w odcieniach fioletu i lawendy na ścianę wschodnią 2.02.
Układ: s od ścianki kolankowej północnej (y = -4619, H = 1199) na południe do ściany drzwiowej (y = -8304, H = 2500), h od posadzki, mm.
Zgodny 1:1 z widokiem elewacji Wschód na arkuszu F-2.02.

Wyniki: PDF wektorowy 1:10 do druku (skalować × 10) i PNG do renderu. Uruchomienie: python tapeta_202.py [katalog]"""
import math
import sys
from pathlib import Path

Y_N, Y_S, SZER, WYS = -4619, -8304, 3686, 2500    # ściana wschodnia 2.02: północ (s=0) -> południe (s=3686)
SKOS = [(0, 1199), (2536, 2500), (3686, 2500)]    # obrys połaci od północy ku południowi, mm
KOL = dict(
    tlo="EFE9F6",           # jasny lawendowo-kremowy ton nieba
    pole="E7DFEF",          # spokojny dół pod oparciem, włącznikiem i szafką nocną
    pas="6E5187",           # cienka listwa rozdzielająca H 1215..1228
    chmura1="E1D4EF",       # delikatna fala tła
    chmura2="CEBCE3",       # lawendowa fala
    chmura3="B9A1D4",       # wrzosowy łuk
    aureola="E9DFF4",       # delikatna poświata wokół księżyca
    galaz="7E6499",         # gałązka botaniczna
    lisc1="A98EC7",         # listek jasny
    lisc2="8C6FAC",         # listek średni
    ksiezyc="EAC56A",       # ciepły złoty półksiężyc i gwiazdki
    sl_ciemny="47315B",     # głęboki śliwkowy kot
    sl_sredni="6B4F86",     # ametystowy kot
    sl_jasny="947BB0",      # wrzosowo-lawendowy kot
    krem="FAF7F3",          # kremowy kot / pierś / łatki
    krem_c="E1D6EA",        # cień kremowego kota
    ucho="DBA8C1",          # delikatny pudrowy róż w uszach
    nos="B57294",           # nosek
    oko="2B1D38",           # oczy, wąsy, delikatne detale
    obroza="D8AF63",        # subtelna złota obróżka / zawieszka
)


def gladka(p, n=14, zam=False):
    """Krzywa Catmulla-Roma przez punkty kontrolne."""
    q = [p[-1], *p, p[0], p[1]] if zam else [p[0], *p, p[-1]]
    w = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            w.append(tuple(
                0.5 * (
                    2 * b[k]
                    + (c[k] - a[k]) * t
                    + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3
                )
                for k in (0, 1)
            ))
    return w if zam else w + [p[-1]]


def elipsa(cx, cy, rx, ry, rot=0, n=48, a0=0, a1=360):
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for i in range(n + 1):
        th = math.radians(a0 + (a1 - a0) * i / n)
        x, y = rx * math.cos(th), ry * math.sin(th)
        out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return out


def wstega(pts, r0, r1=None):
    """Gruba kreska / ogon / łodyga wzdłuż łamanej o zmiennym promieniu r0..r1."""
    if r1 is None:
        r1 = r0
    g, dl = [], []
    m = max(1, len(pts) - 1)
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        r = r0 + (r1 - r0) * (i / m)
        g.append((x + nx * r, y + ny * r))
        dl.append((x - nx * r, y - ny * r))
    return g + dl[::-1]


def gwiazdka(cx, cy, r_out, r_in=None, rot=0):
    """Czteroramienna delikatna gwiazdka / iskierka."""
    if r_in is None:
        r_in = r_out * 0.24
    pts = []
    for i in range(8):
        ang = math.radians(rot + i * 45)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def lisc(cx, cy, dl, szer, kat):
    """Miękki botaniczny listek."""
    ca, sa = math.cos(math.radians(kat)), math.sin(math.radians(kat))
    loc = [(0, 0), (dl * 0.35, szer * 0.55), (dl * 0.72, szer * 0.38), (dl, 0),
           (dl * 0.72, -szer * 0.38), (dl * 0.35, -szer * 0.55)]
    pts = gladka(loc, 8, zam=True)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def kot_siedzacy(d, x0, y0, sk=1.0, odb=1, kol="sl_ciemny", kol_lat="krem"):
    """Smukły siedzący kot o spokojnym profilu (siedzi na linii y0)."""
    T = lambda p: [(x0 + odb * u * sk, y0 + v * sk) for u, v in p]
    # Ogon wywinięty miękko z boku
    ogon = gladka([(-55, 22), (-145, 30), (-195, 95), (-185, 195), (-135, 250), (-110, 295)], 10)
    d(kol, T(wstega(ogon, 22, 14)))
    d(kol, T(elipsa(-110, 295, 14, 14, n=20)))
    # Tułów elegancko zaokrąglony w biodrach i zwężony ku szyi
    tulow = gladka([(-86, 0), (-102, 72), (-86, 178), (-56, 282), (-36, 336),
                    (36, 336), (56, 272), (76, 168), (82, 62), (66, 0)], 10, zam=True)
    d(kol, T(tulow))
    # Jasna pierś i miękkie łapki z przodu
    piers = gladka([(-14, 14), (-32, 108), (-24, 218), (6, 288), (38, 232), (44, 118), (34, 14)], 8, zam=True)
    d(kol_lat, T(piers))
    d(kol_lat, T(elipsa(16, 14, 23, 14, n=24)))
    d(kol_lat, T(elipsa(54, 14, 21, 13, n=24)))
    # Złota obróżka z małym półksiężycem
    obr = gladka([(-46, 326), (0, 310), (46, 322)], 8)
    d("obroza", T(wstega(obr, 6.5, 6.5)))
    d("ksiezyc", T(elipsa(6, 295, 11, 11, n=20)))
    # Głowa
    d(kol, T(elipsa(4, 392, 68, 60, n=40)))
    # Uszy (lewe i prawe)
    uL = gladka([(-56, 428), (-64, 502), (-16, 448)], 6, zam=True)
    uP = gladka([(64, 428), (70, 504), (20, 448)], 6, zam=True)
    d(kol, T(uL)); d(kol, T(uP))
    d("ucho", T(gladka([(-48, 434), (-53, 482), (-23, 446)], 5, zam=True)))
    d("ucho", T(gladka([(55, 434), (59, 484), (27, 446)], 5, zam=True)))
    # Zadowolone przymknięte oczy (łuki)
    for ex in (-24, 28):
        luk = gladka([(ex - 14, 392), (ex, 403), (ex + 14, 392)], 6)
        d("krem" if kol == "sl_ciemny" else "oko", T(wstega(luk, 2.8, 2.8)))
    # Mały nosek i uśmiech
    d("nos", T([( -6, 376), (10, 376), (2, 367)]))
    for sgn in (-1, 1):
        pysz = gladka([(2, 367), (2 + sgn * 7, 357), (2 + sgn * 16, 362)], 6)
        d("krem" if kol == "sl_ciemny" else "oko", T(wstega(pysz, 1.8, 1.8)))
    # Wąsy (po 3 delikatne kreski)
    for sgn in (-1, 1):
        for dy, ang in ((6, 8), (0, 0), (-6, -9)):
            w0 = (2 + sgn * 34, 372 + dy)
            w1 = (2 + sgn * 96, 372 + dy + ang)
            d("oko", T(wstega([w0, w1], 1.3, 0.9)))


def kot_spiacy(d, x0, y0, sk=1.0, odb=1, kol="sl_sredni", kol_lat="krem"):
    """Zwinięty w kłębek śpiący kot (nad poduszkami łóżka)."""
    T = lambda p: [(x0 + odb * u * sk, y0 + v * sk) for u, v in p]
    # Miękki kłębek tułowia
    cialo = gladka([(-145, 0), (-155, 65), (-115, 138), (-30, 168), (65, 158), (138, 108), (156, 38), (140, 0)], 10, zam=True)
    d(kol, T(cialo))
    # Jasna łata na grzbiecie
    lata = gladka([(-65, 148), (-10, 166), (48, 155), (25, 112), (-38, 110)], 8, zam=True)
    d("sl_jasny", T(lata))
    # Głowa oparta na łapkach z przodu po lewej
    d(kol, T(elipsa(-78, 56, 62, 52, rot=-8, n=36)))
    d(kol_lat, T(elipsa(-78, 40, 34, 24, n=28)))
    # Uszy
    d(kol, T(gladka([(-124, 84), (-134, 142), (-90, 102)], 6, zam=True)))
    d(kol, T(gladka([(-48, 96), (-36, 146), (-22, 90)], 6, zam=True)))
    d("ucho", T(gladka([(-118, 90), (-125, 128), (-96, 101)], 5, zam=True)))
    d("ucho", T(gladka([(-46, 98), (-38, 132), (-27, 94)], 5, zam=True)))
    # Zamknięte oczka (łuki w dół — śpi!)
    for ex in (-98, -56):
        luk = gladka([(ex - 12, 56), (ex, 48), (ex + 12, 56)], 6)
        d("oko", T(wstega(luk, 2.4, 2.4)))
    d("nos", T([(-83, 42), (-71, 42), (-77, 35)]))
    # Ogon otulający przód kłębka
    ogon = gladka([(138, 28), (112, 16), (42, 18), (-12, 22)], 10)
    d("sl_ciemny", T(wstega(ogon, 18, 14)))
    d("sl_ciemny", T(elipsa(-12, 22, 14, 14, n=20)))


def kot_przeciagajacy(d, x0, y0, sk=1.0, odb=1, kol="krem", kol_cien="krem_c"):
    """Kremowy kotek w lawendowe łatki, figlarnie sięgający łapką ku gwiazdce."""
    T = lambda p: [(x0 + odb * u * sk, y0 + v * sk) for u, v in p]
    # Ogon miękko falujący za plecami
    ogon = gladka([(-78, 30), (-155, 65), (-188, 145), (-165, 225), (-128, 255)], 10)
    d("sl_jasny", T(wstega(ogon, 20, 13)))
    d("sl_jasny", T(elipsa(-128, 255, 13, 13, n=20)))
    # Tułów pochylony lekko do przodu
    tulow = gladka([(-82, 0), (-92, 80), (-62, 185), (-16, 265), (36, 268), (64, 195), (62, 75), (48, 0)], 10, zam=True)
    d(kol, T(tulow))
    # Lawendowa łatka na grzbiecie i na boku
    d("sl_jasny", T(gladka([(-72, 148), (-88, 92), (-46, 75), (-22, 135)], 8, zam=True)))
    d(kol_cien, T(elipsa(14, 16, 24, 15, n=24)))
    # Podniesiona łapka sięgająca w górę po gwiazdkę
    lapka = gladka([(36, 225), (86, 285), (122, 355)], 8)
    d(kol, T(wstega(lapka, 18, 14)))
    d(kol, T(elipsa(122, 355, 16, 15, n=20)))
    # Głowa lekko uniesiona
    d(kol, T(elipsa(18, 308, 60, 52, rot=12, n=36)))
    # Łatka lawendowa na czole/uchu
    d("sl_jasny", T(gladka([(-38, 336), (-44, 398), (-2, 358)], 6, zam=True)))
    d(kol, T(gladka([(68, 332), (82, 396), (34, 354)], 6, zam=True)))
    d("ucho", T(gladka([(-32, 342), (-36, 382), (-9, 356)], 5, zam=True)))
    d("ucho", T(gladka([(62, 338), (72, 380), (40, 352)], 5, zam=True)))
    # Ciekawe oczka patrzące w górę ku gwiazdce
    for ex, ey in ((4, 316), (44, 322)):
        d("oko", T(elipsa(ex, ey, 7.5, 9, n=20)))
        d("krem", T(elipsa(ex + 2.5, ey + 3, 2.6, 2.6, n=12)))
    d("nos", T([(22, 300), (34, 302), (27, 294)]))
    # Wąsy
    for sgn in (-1, 1):
        for dy, ang in ((5, 6), (-4, -5)):
            d("oko", T(wstega([(26 + sgn * 32, 302 + dy), (26 + sgn * 78, 302 + dy + ang)], 1.2, 0.8)))


def kot_spacerujacy(d, x0, y0, sk=1.0, odb=1, kol="sl_jasny", kol_lat="sl_sredni"):
    """Zgrabny smukły kot w ruchu z dumnie uniesionym ogonem (pod niższą częścią skosu)."""
    T = lambda p: [(x0 + odb * u * sk, y0 + v * sk) for u, v in p]
    # Uniesiony ogon jak miękki znak zapytania
    ogon = gladka([(-94, 135), (-132, 195), (-138, 265), (-118, 318), (-82, 326)], 10)
    d(kol, T(wstega(ogon, 16, 11)))
    d(kol, T(elipsa(-82, 326, 11, 11, n=20)))
    # Tylne i przednie łapki w płynnym kroku (tylne lekko ciemniejsze dla głębi)
    for pts_l, c_l in [
        ([(-76, 115), (-96, 62), (-106, 10)], kol_lat),
        ([(44, 116), (34, 60), (26, 10)], kol_lat),
        ([(-56, 115), (-48, 56), (-36, 10)], kol),
        ([(70, 120), (88, 62), (102, 10)], kol),
    ]:
        d(c_l, T(wstega(gladka(pts_l, 6), 15, 10.5)))
        d(c_l, T(elipsa(pts_l[-1][0] + 5, 10, 14, 9.5, n=20)))
    # Smukły, łukowaty koci grzbiet i brzuch
    tulow = gladka([(-102, 126), (-68, 174), (0, 168), (68, 178), (100, 150), (82, 106), (12, 98), (-66, 98)], 10, zam=True)
    d(kol, T(tulow))
    # Subtelne prążki na grzbiecie
    d(kol_lat, T(gladka([(-46, 170), (-22, 172), (-30, 142), (-52, 145)], 6, zam=True)))
    d(kol_lat, T(gladka([(-8, 169), (16, 170), (8, 142), (-14, 143)], 6, zam=True)))
    # Szyja i głowa
    d(kol, T(elipsa(106, 210, 50, 44, n=36)))
    d(kol, T(gladka([(66, 238), (64, 294), (98, 252)], 6, zam=True)))
    d(kol, T(gladka([(146, 238), (154, 294), (118, 252)], 6, zam=True)))
    d("ucho", T(gladka([(72, 244), (72, 280), (92, 252)], 5, zam=True)))
    d("ucho", T(gladka([(140, 244), (145, 280), (124, 252)], 5, zam=True)))
    for ex in (88, 124):
        luk = gladka([(ex - 9, 212), (ex, 221), (ex + 9, 212)], 6)
        d("oko", T(wstega(luk, 2.2, 2.2)))
    d("nos", T([(102, 198), (112, 198), (107, 191)]))


def galazka(d, pts, strona_lisci, sk=1.0):
    """Delikatna gałązka botaniczna z listkami w odcieniach lawendy."""
    g = gladka(pts, 10)
    d("galaz", wstega(g, 4.5 * sk, 2.2 * sk))
    for i, frac in enumerate((0.22, 0.38, 0.54, 0.70, 0.85)):
        idx = min(len(g) - 2, int(frac * (len(g) - 1)))
        x, y = g[idx]
        dx, dy = g[idx + 1][0] - x, g[idx + 1][1] - y
        ang = math.degrees(math.atan2(dy, dx))
        for sgn in strona_lisci:
            dl = (92 - i * 8) * sk
            d("lisc1" if (i + (1 if sgn > 0 else 0)) % 2 == 0 else "lisc2", lisc(x, y, dl, dl * 0.34, ang + sgn * 38))
    # Listek na czubku
    x, y = g[-1]
    dx, dy = x - g[-2][0], y - g[-2][1]
    d("lisc1", lisc(x, y, 68 * sk, 24 * sk, math.degrees(math.atan2(dy, dx))))


def ksztalty():
    """Lista (kolor_hex, punkty) od spodu do wierzchu. s=0: północ (H=1199), s=3686: południe (H=2500)."""
    k = []
    d = lambda kol, p: k.append((KOL.get(kol, kol), p))

    # 1. Tło górne
    d("tlo", [(0, 0), (SZER, 0), (SZER, WYS), (0, WYS)])

    # 2. Organiczne miękkie fale / wzgórza w odcieniach lawendy i wrzosu podążające za skosem dachu
    fala1 = gladka([(-60, 1290), (420, 1480), (1080, 1730), (1860, 2050), (2550, 2240), (3180, 2180), (3750, 2260)], 12)
    d("chmura1", [(-60, 1200), *fala1, (3750, 1200)])

    fala2 = gladka([(-60, 1230), (620, 1390), (1380, 1650), (2060, 1770), (2740, 1890), (3320, 1780), (3750, 1850)], 12)
    d("chmura2", [(-60, 1200), *fala2, (3750, 1200)])

    fala3 = gladka([(360, 1200), (1050, 1340), (1780, 1490), (2420, 1450), (3080, 1590), (3750, 1520)], 12)
    d("chmura3", [(360, 1200), *fala3, (3750, 1200)])

    # 3. Delikatna poświata i złoty półksiężyc (s=2240, h=2085 — bezpiecznie poniżej skosu H(2240)=2348)
    cx, cy, R = 2240, 2085, 132
    d("aureola", elipsa(cx, cy, 205, 205, n=56))
    zew = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(42, 318, 6)]
    wew = [(cx + 44 + (R * 0.84) * math.cos(math.radians(a)), cy + 12 + (R * 0.84) * math.sin(math.radians(a))) for a in range(298, 56, -6)]
    d("ksiezyc", zew + wew)

    # 4. Delikatne gałązki lawendy / eukaliptusa po obu stronach kompozycji
    galazka(d, [(3020, 1225), (2995, 1480), (2930, 1760), (2810, 2020)], (-1, 1), sk=0.95)
    galazka(d, [(3065, 1225), (3055, 1390), (3010, 1580)], (-1, 1), sk=0.68)
    galazka(d, [(420, 1225), (495, 1340), (620, 1440)], (-1, 1), sk=0.62)

    # 5. Cztery koty w spokojnej, spójnej kompozycji wzdłuż linii h=1227
    # (s=0..3066 widoczne; s=3066..3686 zasłania bok szafy D02 gł. 620)
    kot_spacerujacy(d, 860, 1227, sk=0.90, odb=1, kol="sl_jasny", kol_lat="sl_sredni")
    kot_spiacy(d, 1440, 1227, sk=1.18, odb=1, kol="sl_sredni", kol_lat="krem")
    kot_przeciagajacy(d, 2040, 1227, sk=1.22, odb=1, kol="krem", kol_cien="krem_c")
    kot_siedzacy(d, 2650, 1227, sk=1.32, odb=-1, kol="sl_ciemny", kol_lat="krem")

    # 6. Gwiazdki / iskierki (w tym jedna tuż nad łapką kremowego kotka!)
    for gx, gy, gr, gkol in [
        (2205, 1715, 38, "ksiezyc"),    # nad podniesioną łapką kotka!
        (2135, 1860, 22, "ksiezyc"),
        (2445, 2245, 32, "ksiezyc"),
        (2640, 2170, 24, "ksiezyc"),
        (1940, 1985, 26, "ksiezyc"),
        (1655, 1785, 28, "ksiezyc"),
        (1340, 1625, 20, "ksiezyc"),    # nad śpiącym kotem
        (1415, 1675, 14, "ksiezyc"),
        (1140, 1560, 22, "ksiezyc"),
        (2850, 2290, 26, "ksiezyc"),
    ]:
        d(gkol, gwiazdka(gx, gy, gr))
    for px, py, pr in [(2280, 1805, 9), (2550, 2085, 8), (1780, 1890, 8), (1505, 1690, 7), (2050, 2160, 9), (2750, 2120, 8)]:
        d("ksiezyc", elipsa(px, py, pr, pr, n=16))

    # 7. Spokojny dół pod oparciem D10, włącznikiem KL16, gniazdami i szafką nocną D07
    d("pole", [(0, 0), (SZER, 0), (SZER, 1215), (0, 1215)])
    d("pas", [(0, 1215), (SZER, 1215), (SZER, 1228), (0, 1228)])

    return k


def zapisz(kat):
    from PIL import Image, ImageDraw
    import pymupdf
    kat = Path(kat)
    kat.mkdir(parents=True, exist_ok=True)
    K = ksztalty()
    s = 3
    im = Image.new("RGB", (SZER * s, WYS * s), "#" + KOL["tlo"])
    dr = ImageDraw.Draw(im)
    for c, p in K:
        dr.polygon([(x * s, (WYS - y) * s) for x, y in p], fill="#" + c)
    im.resize((int(SZER * 1.5), int(WYS * 1.5)), Image.LANCZOS).save(kat / "Tapeta_2.02.png")

    f = 72 / 25.4 / 10    # skala 1:10
    doc = pymupdf.open()
    pg = doc.new_page(width=SZER * f, height=WYS * f)
    sh = pg.new_shape()
    for c, p in K:
        sh.draw_polyline([(x * f, (WYS - y) * f) for x, y in p])
        sh.finish(fill=[int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], color=None, closePath=True, width=0)
    sh.commit()
    doc.set_metadata({"title": "Tapeta 2.02 kotkowa, 3686 x 2500 mm, skala 1:10"})
    doc.save(kat / "Tapeta_2.02_druk_1-10.pdf", deflate=True)


if __name__ == "__main__":
    zapisz(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "Srodowisko/_build/pd10/Tapeta")
