"""Tapeta z Lamborghini na ścianę zachodnią 2.04 (P-256). Własny rysunek w stylu Aventadora, bez logo i napisów. Układ: s od drzwi (y = Y0) na północ, h od posadzki, mm.

Wyniki: PDF wektorowy 1:10 do druku (skalować × 10) i PNG do renderu. Uruchomienie: python tapeta_204.py [katalog]"""
import math
import sys
from pathlib import Path

Y0, SZER, WYS = -8304, 3686, 2500               # ściana od drzwi do ścianki kolankowej
SKOS = [(1150, 2500), (3686, 1199)]               # od tego miejsca połać (H z modelu), mm
TYL, DL, DOL = 800, 2210, 1290                    # auto: tył, długość, spód kół
KOL = dict(tlo="ECEEEE", pole="D3DADD", blekit="B9C4CA", srodek="7C8E9B", granat="2F4358", ciemny="15191E",
           koral="F07F14", szyba="1A222B", odblask="56687A", biel="F8F8F6", felga="B4BABF", opona="1B1D20", lakier="F07F13",
           jasny="FF9F3C", sredni="D96A0A", cien="A94E06", swiatlo="FFFFFF", tylne="C8261C")


def gladka(p, n=14, zam=False):
    """Krzywa Catmulla-Roma przez punkty."""
    q = [p[-1], *p, p[0], p[1]] if zam else [p[0], *p, p[-1]]
    w = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            w.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return w if zam else w + [p[-1]]


def kolo(x, y, r, n=72, a0=0, a1=360):
    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def ksztalty():
    """Lista (kolor, punkty) od spodu do wierzchu."""
    k = []
    d = lambda kol, p: k.append((KOL.get(kol, kol), p))
    d("tlo", [(0, 0), (SZER, 0), (SZER, WYS), (0, WYS)])
    # Trzy pasy wyścigowe: poziomo od drzwi, za autem, potem równolegle do skosu
    nach = (1199 - 2500) / (3686 - 1430)
    os_ = [(-40, 1905), (900, 1905), (1500, 1905), (1720, 1893), (1960, 1840)]
    os_ += [(x, 1840 + nach * (x - 1960)) for x in (2300, 2800, 3300, 3760)]
    os_ = gladka(os_, 10)
    def pas(o0, o1):
        g, dl = [], []
        for i, (x, y) in enumerate(os_):
            a, b = os_[max(0, i - 1)], os_[min(len(os_) - 1, i + 1)]
            t = math.hypot(b[0] - a[0], b[1] - a[1])
            nx, ny = -(b[1] - a[1]) / t, (b[0] - a[0]) / t
            g.append((x + nx * o0, y + ny * o0)); dl.append((x + nx * o1, y + ny * o1))
        return g + dl[::-1]
    d("blekit", pas(45, 165)); d("srodek", pas(-85, 25)); d("koral", pas(-140, -105))
    # Dół w jednym spokojnym kolorze: tu są lampka, włącznik i wezgłowie
    d("pole", [(0, 0), (SZER, 0), (SZER, 1215), (0, 1215)])
    d("granat", [(0, 1215), (SZER, 1215), (SZER, 1229), (0, 1229)])
    # Smugi prędkości za autem
    for x0, x1, y, g, c in [(60, 800, 1440, 16, "srodek"), (250, 830, 1500, 9, "granat"), (0, 700, 1372, 9, "blekit"), (420, 860, 1335, 14, "koral"), (120, 620, 1585, 12, "blekit"), (380, 850, 1642, 7, "srodek"), (560, 900, 1284, 7, "granat")]:
        d(c, [(x0, y + g * .5), (x1, y + g), (x1, y), ])
    A = lambda p: [(TYL + u * DL, DOL + v * DL) for u, v in p]
    kt, kp, r = (.206, .0745), (.777, .0725), .0735
    d("AEB7BC", A([(.03 + .47 * (1 + math.cos(t)), .0 + .010 * math.sin(t)) for t in [i * math.pi / 30 for i in range(60)]]))   # cień
    # Podwozie, próg z włókna, dyfuzor i splitter
    d("ciemny", A([(.018, .100), (.030, .046), (.075, .030), (.30, .026), (.70, .024), (.88, .020), (1.004, .022), (1.000, .038), (.95, .060), (.80, .090), (.20, .110)]))
    # Nadwozie: klin jedną linią od nosa po dach, ścięty tył
    linia = [(.004, .186), (.060, .194), (.140, .199), (.230, .210), (.330, .226), (.410, .2365), (.470, .2385), (.520, .234), (.560, .224), (.690, .1755),
             (.735, .1690), (.790, .1610), (.850, .1400), (.915, .1080), (.965, .0790), (.997, .0540)]
    lk = lambda c, n=40: [(c[0] + (r + .013) * math.cos(math.radians(q)), c[1] + (r + .013) * math.sin(math.radians(q))) for q in (n, 62, 90, 118, 180 - n)]      # sześciokątne nadkole
    d("lakier", A(linia + [(.990, .044), (.930, .046), (.868, .060)] + lk(kp) + [(.690, .060), (.660, .046), (.330, .050), (.300, .070)] + lk(kt) + [(.110, .082), (.040, .092), (.016, .128), (.022, .160)]))
    # Płaszczyzny: światło na masce, dachu i błotniku, cień pod ostrym przetłoczeniem drzwi
    d("jasny", A([(.560, .224), (.690, .1755), (.735, .1690), (.790, .1610), (.850, .1400), (.915, .1080), (.965, .0790), (.900, .1080), (.845, .1310), (.785, .1500), (.700, .1640), (.600, .2030)]))
    d("jasny", A([(.004, .186), (.060, .194), (.140, .199), (.230, .210), (.330, .226), (.410, .2365), (.470, .2385), (.520, .234), (.470, .2330), (.400, .2290), (.310, .2140), (.220, .2000), (.130, .1910), (.040, .1860)]))
    d("sredni", A([(.700, .1360), (.655, .1290), (.430, .1130), (.395, .0800), (.330, .0500), (.660, .0460), (.690, .0600), (.688, .0960)]))
    d("cien", A([(.688, .0960), (.640, .0800), (.420, .0700), (.330, .0500), (.660, .0460), (.690, .0600)]))
    d("sredni", A([(.016, .128), (.022, .160), (.110, .1640), (.118, .1420), (.060, .1180)]))
    d("sredni", A([(.868, .0600), (.872, .0850), (.935, .0720), (.990, .0520), (.990, .044), (.930, .046)]))
    d("jasny", A([(.700, .1400), (.655, .1330), (.440, .1175), (.452, .1215), (.655, .1375), (.700, .1450)]))
    # Szyba boczna z jednym ostrzem ku przodowi, słupek i wlot na barku
    d("ciemny", A([(.352, .2060), (.420, .2270), (.475, .2300), (.518, .2255), (.553, .2160), (.678, .1700), (.640, .1665), (.430, .1660), (.392, .1760)]))
    d("szyba", A([(.436, .2230), (.476, .2250), (.515, .2205), (.549, .2115), (.655, .1720), (.445, .1705), (.420, .1770)]))
    d("odblask", A([(.505, .2190), (.540, .2110), (.492, .1740), (.448, .1740)]))
    d("odblask", A([(.553, .2060), (.563, .2025), (.525, .1740), (.512, .1740)]))
    d("lakier", A([(.560, .224), (.690, .1755), (.678, .1720), (.551, .2190)]))
    d("ciemny", A([(.235, .1900), (.330, .2090), (.345, .2020), (.300, .1830)]))
    for i in range(3):                                                                                       # żaluzje pokrywy silnika
        d("ciemny", A([(.120 + .055 * i, .1915 + .0055 * i), (.155 + .055 * i, .1950 + .0060 * i), (.150 + .055 * i, .1890 + .0055 * i), (.118 + .055 * i, .1865 + .0050 * i)]))
    # Duży wlot za drzwiami
    d("ciemny", A([(.300, .1560), (.408, .1520), (.432, .1130), (.396, .0790), (.352, .0830), (.384, .1140), (.366, .1340), (.310, .1400)]))
    d("sredni", A([(.318, .1500), (.396, .1470), (.404, .1400), (.330, .1435)]))
    # Drzwi, klamka, lusterko na wysięgniku
    cz = lambda p, g=.0016: A([(x - g, y) for x, y in p] + [(x + g, y) for x, y in p[::-1]])
    d("cien", cz([(.420, .1650), (.438, .1150), (.415, .0780), (.425, .0560)])); d("cien", cz([(.668, .1650), (.676, .1300), (.655, .0560)]))
    d("cien", A([(.448, .1545), (.488, .1565), (.488, .1530), (.450, .1510)]))
    d("ciemny", A([(.632, .1700), (.640, .1700), (.652, .1890), (.644, .1890)])); d("lakier", A([(.615, .1880), (.628, .2010), (.655, .2000), (.668, .1870), (.640, .1840)])); d("jasny", A([(.622, .1955), (.628, .2010), (.655, .2000), (.659, .1960)]))
    # Skrzydło na wspornikach
    d("ciemny", A([(.052, .1900), (.068, .1920), (.052, .2300), (.040, .2300)])); d("ciemny", A([(-.022, .2400), (.090, .2330), (.112, .2260), (.108, .2210), (-.018, .2290)])); d("lakier", A([(-.026, .2440), (.012, .2415), (.006, .2150), (-.022, .2200)]))
    # Światła w kształcie litery Y, wloty przednie
    d("ciemny", A([(.868, .1230), (.905, .1080), (.952, .0800), (.918, .0830), (.880, .1010)]))
    for q in ([(.875, .1165), (.904, .0985), (.901, .0950), (.874, .1120)], [(.904, .0985), (.944, .0830), (.940, .0810), (.901, .0950)], [(.902, .0985), (.915, .1010), (.917, .0980), (.904, .0950)]):
        d("swiatlo", A(q))
    d("ciemny", A([(.905, .0640), (.972, .0600), (.990, .0460), (.950, .0420), (.915, .0480)])); d("lakier", A([(.936, .0640), (.944, .0635), (.958, .0420), (.950, .0420)]))
    d("ciemny", A([(.008, .1720), (.080, .1700), (.092, .1480), (.020, .1480)]))
    for q in ([(.012, .1680), (.036, .1625), (.036, .1580), (.012, .1635)], [(.012, .1520), (.036, .1580), (.036, .1625), (.012, .1565)], [(.034, .1625), (.074, .1625), (.078, .1580), (.034, .1580)]):
        d("tylne", A(q))
    # Koła: ciemna felga, pięć ramion w kształcie Y, zacisk
    for i, (x, y) in enumerate((kt, kp)):
        d("ciemny", A([(x - r - .013, y + .005)] + lk((x, y))[::-1] + [(x + r + .013, y + .005)]))
        d("opona", A(kolo(x, y, r))); d("33383D", A(kolo(x, y, r * .80))); d("ciemny", A(kolo(x, y, r * .76)))
        d("59616A", A(kolo(x, y, r * .56))); d("ciemny", A(kolo(x, y, r * .30))); d("F2C01E", A(kolo(x, y, r * .60, 24, 100, 160) + kolo(x, y, r * .34, 24, 160, 100)))
        q = lambda rr, a: (x + r * rr * math.cos(math.radians(a)), y + r * rr * math.sin(math.radians(a)))
        for j in range(5):
            a = 72 * j + 18
            d("felga", A([q(.12, a - 60), q(.42, a - 9), q(.42, a + 9), q(.12, a + 60)]))
            for z in (-1, 1):
                d("felga", A([q(.36, a - 9 * z), q(.77, a + 17 * z), q(.77, a + 25 * z), q(.42, a + 9 * z)]))
        d("felga", A(kolo(x, y, r * .15))); d("ciemny", A(kolo(x, y, r * .08)))
    return k


def zapisz(kat):
    from PIL import Image, ImageDraw
    import pymupdf
    kat = Path(kat); kat.mkdir(parents=True, exist_ok=True)
    K = ksztalty()
    s = 3
    im = Image.new("RGB", (SZER * s, WYS * s), "#" + KOL["tlo"]); dr = ImageDraw.Draw(im)
    for c, p in K:
        dr.polygon([(x * s, (WYS - y) * s) for x, y in p], fill="#" + c)
    im.resize((int(SZER * 1.5), int(WYS * 1.5)), Image.LANCZOS).save(kat / "Tapeta_2.04.png")
    f = 72 / 25.4 / 10                                    # 1:10
    doc = pymupdf.open(); pg = doc.new_page(width=SZER * f, height=WYS * f); sh = pg.new_shape()
    for c, p in K:
        sh.draw_polyline([(x * f, (WYS - y) * f) for x, y in p]); sh.finish(fill=[int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], color=None, closePath=True, width=0)
    sh.commit(); doc.set_metadata({"title": "Tapeta 2.04, 3686 x 2500 mm, skala 1:10"}); doc.save(kat / "Tapeta_2.04_druk_1-10.pdf", deflate=True)


if __name__ == "__main__":
    zapisz(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "Srodowisko/_build/pd10/Tapeta")
