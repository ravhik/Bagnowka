"""Tapeta z samochodem na ścianę zachodnią 2.04 (P-255). Własny rysunek, bez marek. Układ: s od drzwi (y = Y0) na północ, h od posadzki, mm.

Wyniki: PDF wektorowy 1:10 do druku (skalować × 10) i PNG do renderu. Uruchomienie: python tapeta_204.py [katalog]"""
import math
import sys
from pathlib import Path

Y0, SZER, WYS = -8304, 3686, 2500               # ściana od drzwi do ścianki kolankowej
SKOS = [(1150, 2500), (3686, 1199)]               # od tego miejsca połać (H z modelu), mm
TYL, DL, DOL = 800, 2210, 1290                    # auto: tył, długość, spód kół
KOL = dict(tlo="E9EFF2", pole="BCD3E1", blekit="8FB6D0", srodek="5E8FB5", granat="27476B", ciemny="16293F",
           koral="E0683C", szyba="1B2E42", odblask="6F97B5", biel="F7F8F7", felga="C9D3DA", opona="20272E", lakier="2F6599", swiatlo="FFF3C9", tylne="D8432F")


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
    kt, kp, r = (.192, .078), (.805, .0755), .0775
    d("9FB6C4", A([(.03 + .47 * (1 + math.cos(t)), .0 + .012 * math.sin(t)) for t in [i * math.pi / 30 for i in range(60)]]))   # cień
    # Nadwozie
    gora = gladka([(.012, .085), (.0, .128), (.004, .168), (.03, .186), (.10, .194), (.19, .203), (.28, .222), (.37, .243), (.455, .252), (.53, .246), (.61, .217), (.675, .183), (.74, .166), (.805, .160), (.87, .143), (.93, .112), (.975, .078), (.998, .052), (.99, .034)])
    dol = [(.93, .027), (.70, .026), (.40, .026), (.12, .030), (.03, .046)]
    d("lakier", A(gora + dol))
    d("granat", A(gladka([(.012, .085), (.10, .098), (.30, .094), (.40, .070), (.66, .064), (.72, .080), (.90, .070), (.99, .044)]) + [(.99, .034), (.93, .027), (.12, .030), (.03, .046)]))
    d("odblask", A(gladka([(.006, .166), (.10, .180), (.20, .186), (.30, .176)]) + gladka([(.30, .170), (.20, .177), (.10, .172), (.006, .156)])))
    d("odblask", A(gladka([(.70, .166), (.80, .150), (.88, .128), (.95, .090)]) + gladka([(.945, .086), (.88, .119), (.80, .141), (.71, .156)])))
    # Szyby
    d("szyba", A(gladka([(.285, .206), (.37, .231), (.455, .240), (.53, .234), (.60, .208), (.655, .180)]) + gladka([(.655, .176), (.56, .172), (.44, .173), (.35, .180), (.285, .202)])))
    d("lakier", A([(.418, .245), (.436, .245), (.462, .170), (.440, .170)]))
    d("odblask", A([(.53, .226), (.556, .218), (.500, .180), (.470, .180)]))
    d("odblask", A([(.572, .211), (.580, .208), (.528, .180), (.518, .180)]))
    # Wlot, drzwi, próg
    d("ciemny", A(gladka([(.300, .152), (.375, .168), (.418, .160)], 8) + gladka([(.400, .118), (.355, .104), (.322, .118)], 8)))
    d("koral", A([(.31, .147), (.40, .160), (.406, .154), (.318, .141)]))
    d("ciemny", A(gladka([(.436, .166), (.428, .120), (.450, .074)]) + gladka([(.4535, .074), (.4315, .120), (.4395, .166)])))
    d("ciemny", A(gladka([(.665, .176), (.690, .130), (.668, .072)]) + gladka([(.6645, .072), (.6865, .130), (.6615, .176)])))
    d("biel", A([(.47, .139), (.505, .140), (.505, .135), (.47, .134)]))
    d("koral", A([(.29, .048), (.72, .044), (.72, .037), (.29, .040)]))
    d("lakier", A(gladka([(.640, .186), (.664, .200), (.676, .194), (.668, .182)], 8, True)))             # lusterko
    # Skrzydło, światła, splitter
    d("ciemny", A([(-.012, .222), (.105, .228), (.108, .219), (-.010, .210)])); d("ciemny", A([(.040, .186), (.052, .187), (.066, .222), (.054, .222)]))
    d("tylne", A([(.002, .150), (.040, .156), (.042, .147), (.001, .140)]))
    d("swiatlo", A(gladka([(.885, .119), (.925, .101), (.955, .078)], 8) + gladka([(.935, .079), (.905, .092)], 8)))
    d("ciemny", A([(.86, .030), (1.004, .032), (1.004, .023), (.86, .020)]))
    d("ciemny", A([(.0, .072), (.055, .060), (.09, .034), (.03, .034)]))
    # Koła
    for i, (x, y) in enumerate((kt, kp)):
        d("ciemny", A(kolo(x, y + .003, r + .0095, a0=-8, a1=188)))
        d("opona", A(kolo(x, y, r)))
        d("felga", A(kolo(x, y, r * .70))); d("ciemny", A(kolo(x, y, r * .62))); d("koral", A(kolo(x, y, r * .50, 24, 20, 80) + kolo(x, y, r * .32, 24, 80, 20)))
        for j in range(10):
            a = math.radians(36 * j + 9)
            q = lambda rr, da: (x + r * rr * math.cos(a + da), y + r * rr * math.sin(a + da))
            d("felga", A([q(.10, -.5), q(.66, -.075), q(.66, .075), q(.10, .5)]))
        d("felga", A(kolo(x, y, r * .15))); d("koral", A(kolo(x, y, r * .075)))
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
