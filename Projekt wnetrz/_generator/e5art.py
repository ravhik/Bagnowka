# -*- coding: utf-8 -*-
"""E5 — realistyczne elementy rozwinięć (widok z przodu, 1:25): wypełnienia materiałowe w kolorach palety E3, AGD, armatura,
ceramika, szkło, drzwi i okna, podział płytek. Wszystkie funkcje rysują w układzie lokalnym E (s, z) [mm]."""
import math

# ---------------------------------------------------------------- kolory (E3 / paleta K1…K12)
C = dict(wall=(236, 229, 220), front=(243, 239, 233), oak=(195, 156, 110), oak_d=(170, 132, 90), stone=(238, 232, 221), tile=(226, 216, 201),
         floor=(218, 208, 194), steel=(196, 196, 192), steel_d=(150, 150, 146), black=(46, 46, 46), glass=(205, 224, 232), metal=(126, 124, 120),
         white=(250, 250, 248), wood=(217, 181, 138), led=(255, 214, 140), fabric=(191, 180, 166), mirror=(214, 226, 232), lacquer=(243, 239, 233))
LYR = dict(fill="W-ROZW-WYPELNIENIA", line="W-ROZW-AGD", furn="W-ROZW-MEBLE", fin="W-ROZW-OKLADZINY", hid="W-ROZW-UKRYTE", open="W-ROZW-OTWORY",
           osw="W-ROZW-OSW", tex="W_ROZW_FAKTURA")


def fill(E, pts, rgb, lay=None):
    """Wypełnienie pełne w kolorze materiału (pod liniami — rysować przed obrysami)."""
    h = E.msp.add_hatch(dxfattribs={"layer": lay or LYR["fill"]})
    h.rgb = rgb
    h.set_solid_fill(rgb=rgb)
    h.paths.add_polyline_path([E.T(*p) for p in pts], is_closed=True)
    return h


def rfill(E, s0, z0, s1, z1, rgb):
    return fill(E, [(s0, z0), (s1, z0), (s1, z1), (s0, z1)], rgb)


def grain(E, s0, z0, s1, z1, step=90):
    """Usłojenie pionowe (okleina dąb)."""
    x = s0 + step / 2
    k = 0
    while x < s1:
        dx = 12 * math.sin(k * 1.7)
        E.line((x + dx, z0 + 8), (x - dx, z1 - 8), LYR["tex"], color=33)
        x += step + 25 * math.sin(k)
        k += 1


def tiles(E, s0, z0, s1, z1, tw=600, th=1200, s_ref=None, z_ref=0.0):
    """Siatka fug płytek (tw × th) w prostokącie; s_ref — oś odniesienia pionowej fugi."""
    rfill(E, s0, z0, s1, z1, C["tile"])
    ref = s0 if s_ref is None else s_ref
    k = math.floor((s0 - ref) / tw)
    x = ref + k * tw
    while x <= s1:
        if s0 < x < s1:
            E.line((x, z0), (x, z1), LYR["tex"], color=8)
        x += tw
    z = z_ref
    while z <= z1:
        if z0 < z < z1:
            E.line((s0, z), (s1, z), LYR["tex"], color=8)
        z += th
    E.rect(s0, z0, s1, z1, LYR["fin"])


# ---------------------------------------------------------------- AGD i armatura
def oven(E, s0, s1, z0, z1):
    """Piekarnik do zabudowy 60: rama stal, drzwi szkło czarne z szybą, listwa sterowania z wyświetlaczem i pokrętłami, uchwyt."""
    rfill(E, s0 + 3, z0, s1 - 3, z1, C["steel"])
    rfill(E, s0 + 15, z0 + 12, s1 - 15, z1 - 105, C["black"])
    E.rect(s0 + 3, z0, s1 - 3, z1, LYR["line"], lineweight=35)
    E.rect(s0 + 15, z0 + 12, s1 - 15, z1 - 105, LYR["line"])
    E.rect(s0 + 90, z0 + 70, s1 - 90, z1 - 190, LYR["line"], color=8)                          # szyba
    c = (s0 + s1) / 2
    E.rect(c - 70, z1 - 80, c + 70, z1 - 35, LYR["line"])                                          # wyświetlacz
    for dx in (-190, 190):
        E.msp.add_circle(E.T(c + dx, z1 - 57), 20 * E.k, dxfattribs={"layer": LYR["line"]})
    E.rect(s0 + 90, z1 - 150, s1 - 90, z1 - 132, LYR["line"], lineweight=35)                      # uchwyt
    for x in (s0 + 110, s1 - 110):
        E.line((x, z1 - 132), (x, z1 - 105), LYR["line"])


def hob(E, s0, s1, z):
    rfill(E, s0 + 10, z, s1 - 10, z + 6, C["black"])
    E.rect(s0 + 10, z, s1 - 10, z + 6, LYR["line"], lineweight=35)


def hood(E, s0, s1, zb, top, chim=300):
    """Okap przyścienny: daszek stal z listwą sterowania i filtrem, komin z osłon teleskopowych."""
    c = (s0 + s1) / 2
    rfill(E, c - chim / 2, zb + 70, c + chim / 2, top, C["steel"])
    rfill(E, s0, zb, s1, zb + 70, C["steel"])
    E.rect(s0, zb, s1, zb + 70, LYR["line"], lineweight=35)
    E.rect(c - chim / 2, zb + 70, c + chim / 2, top, LYR["line"], lineweight=35)
    E.line((c - chim / 2, (zb + top) / 2 + 150), (c + chim / 2, (zb + top) / 2 + 150), LYR["line"])      # styk osłon
    E.line((c - chim / 2 + 10, (zb + top) / 2 + 150), (c - chim / 2 + 10, top), LYR["line"], color=8)
    E.line((s0 + 40, zb + 20), (s1 - 40, zb + 20), LYR["line"], color=8)                           # filtr
    for dx in (-60, -20, 20, 60):
        E.msp.add_circle(E.T(c + dx, zb + 47), 8 * E.k, dxfattribs={"layer": LYR["line"]})           # przyciski


def sink_tap(E, c, ct, bw=650, filt=True):
    """Zlew podwieszany (przerywany) i bateria z wylewką łukową (Catris-S Flexo) + uchwyt filtra."""
    E.rect(c - bw / 2, ct - 220, c + bw / 2, ct - 20, LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)
    fill(E, [(c - 25, ct), (c + 25, ct), (c + 25, ct + 300), (c - 25, ct + 300)], C["steel"])
    E.rect(c - 25, ct, c + 25, ct + 300, LYR["line"], lineweight=35)
    pts = [(c + 15 * math.cos(a) - 140 + 140 * math.cos(a), ct + 300 + 140 * math.sin(a)) for a in [i * math.pi / 12 for i in range(13)]]
    E.poly([(c + 20, ct + 300)] + [(c - 140 + 160 * math.cos(a), ct + 300 + 160 * math.sin(a)) for a in [i * math.pi / 12 for i in range(13)]],
           LYR["line"], lineweight=50)
    E.line((c - 300, ct + 300), (c - 300, ct + 230), LYR["line"], lineweight=50)                    # wylewka
    E.line((c + 25, ct + 220), (c + 110, ct + 260), LYR["line"], lineweight=35)                    # dźwignia
    if filt:
        E.line((c + 70, ct), (c + 70, ct + 160), LYR["line"], lineweight=25)


def fridge_cube(E, s0, s1, z1):
    """Lodówka Haier 70 (Cube): 2 drzwi górne + 2 szuflady dolne, stal, uchwyty wpuszczane."""
    rfill(E, s0, 10, s1, z1, C["steel"])
    m = (s0 + s1) / 2
    zd = z1 * 0.56
    E.rect(s0, 10, s1, z1, LYR["line"], lineweight=35)
    E.line((m, zd), (m, z1), LYR["line"])
    E.line((s0, zd), (s1, zd), LYR["line"])
    E.line((s0, zd * 0.5), (s1, zd * 0.5), LYR["line"])
    E.line((m - 25, zd + 300), (m - 25, z1 - 300), LYR["line"], color=8)
    E.line((m + 25, zd + 300), (m + 25, z1 - 300), LYR["line"], color=8)
    for z in (zd - 50, zd * 0.5 - 50):
        E.line((m - 200, z), (m + 200, z), LYR["line"], color=8)
    E.rect(m - 330, z1 - 260, m - 230, z1 - 180, LYR["line"], color=8)                             # panel


def fridge_single(E, s0, s1, z1):
    """Chłodziarka bez zamrażalnika (jedne drzwi)."""
    rfill(E, s0, 10, s1, z1, C["white"])
    E.rect(s0, 10, s1, z1, LYR["line"], lineweight=35)
    E.rect(s1 - 70, z1 * 0.55, s1 - 45, z1 * 0.85, LYR["line"])


def coffee(E, s, ct):
    """Ekspres kolbowy (Solis) z młynkiem obok."""
    w = 300
    rfill(E, s, ct, s + w, ct + 380, C["steel"])
    E.rect(s, ct, s + w, ct + 380, LYR["line"])
    E.rect(s + 20, ct, s + w - 20, ct + 25, LYR["line"])                                          # tacka
    E.rect(s + 110, ct + 190, s + 190, ct + 230, LYR["line"])                                      # grupa
    E.line((s + 190, ct + 210), (s + 300, ct + 200), LYR["line"], lineweight=50)                   # kolba
    E.msp.add_circle(E.T(s + 150, ct + 320), 30 * E.k, dxfattribs={"layer": LYR["line"]})        # manometr
    g = s + w + 60
    rfill(E, g, ct, g + 150, ct + 260, C["black"])
    E.rect(g, ct, g + 150, ct + 260, LYR["line"])
    E.poly([(g + 20, ct + 260), (g + 130, ct + 260), (g + 150, ct + 400), (g, ct + 400)], LYR["line"], close=True)   # pojemnik


def stool(E, c, seat=650):
    """Hoker z oparciem: siedzisko, nogi, podnóżek."""
    rfill(E, c - 210, seat - 50, c + 210, seat, C["fabric"])
    E.rect(c - 210, seat - 50, c + 210, seat, LYR["furn"])
    E.rect(c - 180, seat, c + 180, seat + 250, LYR["furn"])
    for x0, x1 in ((c - 170, c - 140), (c + 170, c + 140)):
        E.line((x0, 0), (x1, seat - 50), LYR["furn"], lineweight=35)
    E.line((c - 160, 260), (c + 160, 260), LYR["furn"])


def pendant(E, s0, s1, z, top):
    rfill(E, s0, z, s1, z + 45, C["black"])
    E.rect(s0, z, s1, z + 45, LYR["osw"], lineweight=35)
    for x in (s0 + 150, s1 - 150):
        E.line((x, z + 45), (x, top), LYR["osw"])
    E.rect((s0 + s1) / 2 - 80, top - 20, (s0 + s1) / 2 + 80, top, LYR["osw"])
    E.line((s0 + 20, z), (s1 - 20, z), LYR["osw"], color=1, lineweight=50)


def microwave(E, s, ct, w=500, h=300):
    rfill(E, s, ct, s + w, ct + h, C["black"])
    E.rect(s, ct, s + w, ct + h, LYR["line"])
    E.rect(s + 30, ct + 40, s + w - 140, ct + h - 40, LYR["line"], color=8)
    E.rect(s + w - 110, ct + 60, s + w - 30, ct + h - 60, LYR["line"], color=8)


def airfryer(E, s, ct):
    rfill(E, s, ct, s + 300, ct + 330, C["black"])
    E.poly([(s, ct), (s + 300, ct), (s + 300, ct + 280), (s + 260, ct + 330), (s + 40, ct + 330), (s, ct + 280)], LYR["line"], close=True)
    E.rect(s + 60, ct + 40, s + 240, ct + 180, LYR["line"], color=8)
    E.line((s + 110, ct + 110), (s + 190, ct + 110), LYR["line"], lineweight=50)


def robot(E, s, ct):
    rfill(E, s, ct, s + 330, ct + 160, C["white"])
    E.rect(s, ct, s + 330, ct + 160, LYR["line"])
    E.poly([(s + 60, ct + 160), (s + 270, ct + 160), (s + 250, ct + 330), (s + 80, ct + 330)], LYR["line"], close=True)
    E.msp.add_circle(E.T(s + 165, ct + 80), 35 * E.k, dxfattribs={"layer": LYR["line"]})


# ---------------------------------------------------------------- ceramika i łazienka
def wc(E, c, flush_h=1000):
    """WC podwieszane (front): miska, deska; przycisk spłukujący na zabudowie stelaża."""
    fill(E, [(c - 180, 400), (c + 180, 400), (c + 160, 300), (c + 90, 260), (c - 90, 260), (c - 160, 300)], C["white"])
    E.poly([(c - 180, 400), (c + 180, 400), (c + 160, 300), (c + 90, 260), (c - 90, 260), (c - 160, 300)], LYR["line"], close=True, lineweight=35)
    E.rect(c - 185, 400, c + 185, 425, LYR["line"])
    rfill(E, c - 120, flush_h - 80, c + 120, flush_h + 80, C["metal"])
    E.rect(c - 120, flush_h - 80, c + 120, flush_h + 80, LYR["line"])
    E.line((c, flush_h - 80), (c, flush_h + 80), LYR["line"])


def bidet_spray(E, s, h=650):
    rfill(E, s - 30, h - 50, s + 30, h + 50, C["metal"])
    E.rect(s - 30, h - 50, s + 30, h + 50, LYR["line"])
    E.poly([(s, h - 50), (s - 20, h - 300), (s + 40, h - 420)], LYR["line"])


def basin_tap(E, c, ct, wall=False):
    """Umywalka podblatowa (przerywana) + bateria Talis E stojąca."""
    E.rect(c - 250, ct - 170, c + 250, ct - 20, LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)
    fill(E, [(c - 25, ct), (c + 25, ct), (c + 25, ct + 220), (c - 25, ct + 220)], C["metal"])
    E.rect(c - 25, ct, c + 25, ct + 220, LYR["line"], lineweight=35)
    E.poly([(c - 25, ct + 220), (c - 25, ct + 240), (c - 130, ct + 240), (c - 130, ct + 220)], LYR["line"])
    E.line((c + 25, ct + 200), (c + 90, ct + 230), LYR["line"], lineweight=35)


def mirror(E, s0, s1, z0, z1, led_sides=True):
    rfill(E, s0, z0, s1, z1, C["mirror"])
    E.rect(s0, z0, s1, z1, LYR["line"], lineweight=35)
    for k in range(3):
        x = s0 + (s1 - s0) * (0.2 + 0.25 * k)
        E.line((x, z0 + 80), (x + 120, z0 + 260), LYR["line"], color=8)
    if led_sides:
        for x in (s0 + 40, s1 - 40):
            E.line((x, z0 + 60), (x, z1 - 60), LYR["osw"], linetype="DASHED2", ltscale=25 * 0.4, lineweight=50)


def shower(E, s0, s1, top=2000, door=(None, None), mixer=None, head=None, hand=None):
    """Kabina: szkło 8 mm w profilach, drzwi uchylne (door = (s0, s1)), bateria podtynkowa, deszczownica, słuchawka."""
    rfill(E, s0, 20, s1, top, C["glass"])
    E.rect(s0, 20, s1, top, LYR["line"], lineweight=35)
    for x in (s0 + 15, s1 - 15):
        E.line((x, 20), (x, top), LYR["line"], color=8)
    if door[0] is not None:
        E.rect(door[0], 30, door[1], top - 10, LYR["line"])
        E.rect(door[1] - 60, 950, door[1] - 40, 1250, LYR["line"])
        E.line((door[0], 30), (door[1], (top) / 2), LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)
        E.line((door[1], top / 2), (door[0], top - 10), LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)
    if mixer:
        E.rect(mixer - 80, 1000, mixer + 80, 1160, LYR["line"])
        E.msp.add_circle(E.T(mixer, 1080), 45 * E.k, dxfattribs={"layer": LYR["line"]})
    if head:
        E.line((head, top + 200), (head, top + 100), LYR["line"], lineweight=50)
        E.rect(head - 150, top + 80, head + 150, top + 100, LYR["line"], lineweight=50)
    if hand:
        E.line((hand, 1100), (hand, 1900), LYR["line"], lineweight=35)
        E.rect(hand - 30, 1600, hand + 30, 1800, LYR["line"])


def towel_rail(E, s0, s1, z0, z1):
    for x in (s0, s1 - 30):
        E.rect(x, z0, x + 30, z1, LYR["line"])
    z = z0 + 60
    while z < z1 - 40:
        E.line((s0 + 30, z), (s1 - 30, z), LYR["line"])
        z += 70 if (z - z0) % 600 < 400 else 140


def tv(E, s0, s1, z0, z1):
    rfill(E, s0, z0, s1, z1, C["black"])
    E.rect(s0, z0, s1, z1, LYR["line"], lineweight=50)
    E.rect(s0 + 12, z0 + 12, s1 - 12, z1 - 12, LYR["line"], color=8)
    E.line((s0 + 0.15 * (s1 - s0), z0 + 0.3 * (z1 - z0)), (s0 + 0.35 * (s1 - s0), z0 + 0.8 * (z1 - z0)), LYR["line"], color=8)


def speaker(E, s0, s1, z1):
    rfill(E, s0, 0, s1, z1, C["black"])
    E.rect(s0, 0, s1, z1, LYR["line"], lineweight=35)
    c = (s0 + s1) / 2
    for z, r in ((z1 - 120, 35), (z1 - 330, 75), (z1 - 560, 75)):
        E.msp.add_circle(E.T(c, z), r * E.k, dxfattribs={"layer": LYR["line"]})


def door_leaf(E, s0, s1, z1, hinge="L", frame=60, rgb=None, handle=True):
    """Drzwi wewnętrzne: ościeżnica, skrzydło, klamka po stronie przeciwnej do zawiasów, linie otwierania."""
    rfill(E, s0, 0, s1, z1, rgb or C["lacquer"])
    E.rect(s0, 0, s1, z1, LYR["open"], lineweight=35)
    E.rect(s0 + frame, 10, s1 - frame, z1 - frame, LYR["open"])
    if handle:
        hx = s1 - frame - 70 if hinge == "L" else s0 + frame + 70
        E.rect(hx - 10, 1000, hx + 10, 1080, LYR["open"])
        E.line((hx, 1040), (hx + (-120 if hinge == "L" else 120), 1040), LYR["open"], lineweight=35)
    hs, os_ = (s0 + frame, s1 - frame) if hinge == "L" else (s1 - frame, s0 + frame)
    E.line((os_, 10), (hs, z1 / 2), LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)
    E.line((hs, z1 / 2), (os_, z1 - frame), LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)


def window_fix(E, s0, s1, z0, z1, frame=70):
    """Okno stałe (FIX): rama, szyba, bez znaków otwierania."""
    rfill(E, s0, z0, s1, z1, C["oak"])
    rfill(E, s0 + frame, z0 + frame, s1 - frame, z1 - frame, C["glass"])
    E.rect(s0, z0, s1, z1, LYR["open"], lineweight=35)
    E.rect(s0 + frame, z0 + frame, s1 - frame, z1 - frame, LYR["open"])
    for k in range(3):
        x = s0 + (s1 - s0) * (0.15 + 0.3 * k)
        E.line((x, z0 + 0.15 * (z1 - z0)), (x + 0.12 * (s1 - s0), z0 + 0.45 * (z1 - z0)), LYR["open"], color=8)


def window_open(E, s0, s1, z0, z1, kind="RU", hinge="R", frame=70, handle_both=False):
    """Okno otwierane: rama + skrzydło, znaki otwierania (RU / R), klamka (dwustronna — oznaczenie)."""
    rfill(E, s0, z0, s1, z1, C["oak"])
    a, b, c, d = s0 + frame + 50, z0 + frame + 50, s1 - frame - 50, z1 - frame - 50
    rfill(E, a, b, c, d, C["glass"])
    E.rect(s0, z0, s1, z1, LYR["open"], lineweight=35)
    E.rect(s0 + frame, z0 + frame, s1 - frame, z1 - frame, LYR["open"])
    E.rect(a, b, c, d, LYR["open"])
    hs, os_ = (c, a) if hinge == "R" else (a, c)
    E.line((os_, b), (hs, (b + d) / 2), LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)
    E.line((hs, (b + d) / 2), (os_, d), LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)
    if kind == "RU":
        E.line((a, b), ((a + c) / 2, d), LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)
        E.line(((a + c) / 2, d), (c, b), LYR["hid"], linetype="DASHED", ltscale=25 * 0.15)
    hx = os_ + (20 if os_ < hs else -45)
    E.rect(hx, (b + d) / 2 - 80, hx + 25, (b + d) / 2 + 80, LYR["open"])


def disc(E, s, z, r, rgb=(255, 255, 255)):
    """Tło (białe) pod numerem / opisem — przykrywa fakturę."""
    pts = [(s + r * math.cos(a), z + r * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]]
    return fill(E, pts, rgb)
