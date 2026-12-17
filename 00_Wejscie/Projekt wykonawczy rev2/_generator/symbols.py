# -*- coding: utf-8 -*-
"""Biblioteka symboli (bloki) — wymiary w mm papieru.

Rzuty (PL_*): wg PN-EN 60617-11 (symbole instalacyjne na planach), rozszerzone o oznaczenia
systemowe z legendy K00 (Konstruktorska W-04) i rozdz. 3.0 specyfikacji.
Schematy (S_*): wg PN-EN 60617-2/-6/-7 (łączniki, zabezpieczenia, maszyny, przekształtniki).

Konwencja symboli ściennych: punkt wstawienia = lico ściany, oś +Y w głąb pomieszczenia.
Teksty wewnątrz symboli (cyfry, litery) dodaje generator osobno — zawsze poziomo.
"""
import math

ATTRS = ["ID", "POM", "H", "ROZDZ", "ADRES", "OBWOD", "KABEL", "GR", "OPIS"]


def _attdefs(blk):
    for i, tag in enumerate(ATTRS):
        a = blk.add_attdef(tag, insert=(0, -1.0 - i * 0.5), height=0.4,
                           dxfattribs={"layer": "0", "flags": 1})  # 1 = niewidoczny
        a.dxf.prompt = tag


def _circle(b, c, r, **kw):
    b.add_circle(c, r, dxfattribs={"layer": "0", **kw})


def _line(b, p1, p2, **kw):
    b.add_line(p1, p2, dxfattribs={"layer": "0", **kw})


def _pl(b, pts, close=False, **kw):
    b.add_lwpolyline(pts, close=close, dxfattribs={"layer": "0", **kw})


def _arc(b, c, r, a1, a2, **kw):
    b.add_arc(c, r, a1, a2, dxfattribs={"layer": "0", **kw})


def _fill(b, pts):
    h = b.add_hatch(dxfattribs={"layer": "0"})
    h.paths.add_polyline_path(pts, is_closed=True)
    h.set_solid_fill()


def _fill_circle(b, c, r, n=24):
    _fill(b, [(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n))
              for k in range(n)])


def _cross_in_circle(b, c, r):
    _circle(b, c, r)
    k = r * math.cos(math.radians(45))
    _line(b, (c[0] - k, c[1] - k), (c[0] + k, c[1] + k))
    _line(b, (c[0] - k, c[1] + k), (c[0] + k, c[1] - k))


def define_plan_blocks(doc):
    B = doc.blocks

    def nb(name):
        if name in B:
            return None
        blk = B.new(name=name)
        return blk

    # --- oświetlenie
    if (b := nb("PL_OSW")) is not None:
        _cross_in_circle(b, (0, 0), 2.2); _attdefs(b)
    if (b := nb("PL_OSW_DIM")) is not None:
        _cross_in_circle(b, (0, 0), 2.2)
        _line(b, (-3.0, -3.0), (3.0, 3.0))
        _fill(b, [(3.0, 3.0), (1.9, 2.3), (2.3, 1.9)]); _attdefs(b)
    if (b := nb("PL_OSW_WISZACA")) is not None:
        _cross_in_circle(b, (0, 0), 2.2); _circle(b, (0, 0), 3.0); _attdefs(b)
    if (b := nb("PL_KINKIET")) is not None:
        _line(b, (0, 0), (0, 1.0)); _cross_in_circle(b, (0, 3.0), 2.0)
        _line(b, (-2.0, 1.0), (2.0, 1.0)); _attdefs(b)
    if (b := nb("PL_OSW_NOC")) is not None:  # oprawa przypodłogowa / nocna
        _line(b, (0, 0), (0, 0.6)); _cross_in_circle(b, (0, 2.1), 1.5)
        _line(b, (-1.9, 0.6), (1.9, 0.6)); _line(b, (-1.9, 0.0), (1.9, 0.0)); _attdefs(b)
    if (b := nb("PL_LED")) is not None:  # punkt zasilania taśmy LED (wypust)
        _fill_circle(b, (0, 0), 0.9); _circle(b, (0, 0), 1.6); _attdefs(b)
    if (b := nb("PL_PSU")) is not None:  # zasilacz LED lokalny ~/=
        _pl(b, [(-1.7, -1.7), (1.7, -1.7), (1.7, 1.7), (-1.7, 1.7)], True)
        _line(b, (-1.7, -1.7), (1.7, 1.7))
        _arc(b, (-0.85, 1.05), 0.35, 0, 180); _arc(b, (-0.15, 1.05), 0.35, 180, 360)
        _line(b, (0.4, -0.8), (1.3, -0.8)); _line(b, (0.4, -1.15), (1.3, -1.15)); _attdefs(b)
    if (b := nb("PL_LED_GR")) is not None:  # znacznik grupy (litera osobno)
        _circle(b, (0, 0), 2.1); _attdefs(b)
    # --- sterowanie
    if (b := nb("PL_KL")) is not None:  # stacja przycisków 24 V
        _line(b, (0, 0), (0, 0.8)); _pl(b, [(-2.6, 0.8), (2.6, 0.8), (2.6, 4.4), (-2.6, 4.4)], True)
        _fill(b, [(-2.6, 0.8), (-1.6, 0.8), (-1.6, 4.4), (-2.6, 4.4)]); _attdefs(b)
    if (b := nb("PL_CZ_SUF")) is not None:  # czujnik obecności sufitowy (litera w środku)
        _circle(b, (0, 0), 2.6); _attdefs(b)
    if (b := nb("PL_CZ_SCIANA")) is not None:  # czujnik ruchu przypodłogowy / ścienny
        _line(b, (0, 0), (0, 0.6)); _circle(b, (0, 3.0), 2.4); _attdefs(b)
    if (b := nb("PL_PANEL")) is not None:  # tablet PoE w puszce
        _line(b, (0, 0), (0, 0.7)); _pl(b, [(-3.2, 0.7), (3.2, 0.7), (3.2, 4.7), (-3.2, 4.7)], True)
        _pl(b, [(-2.5, 1.3), (2.5, 1.3), (2.5, 4.1), (-2.5, 4.1)], True); _attdefs(b)
    # --- gniazda / siła
    if (b := nb("PL_GN")) is not None:  # gniazdo ze stykiem ochronnym
        _line(b, (0, 0), (0, 1.0)); _arc(b, (0, 2.9), 1.9, 180, 360)
        _line(b, (-1.9, 2.9), (1.9, 2.9)); _line(b, (-2.6, 2.9), (2.6, 2.9)); _attdefs(b)
    if (b := nb("PL_GN_H")) is not None:  # gniazdo hermetyczne IP44/IP55 (zaczernione)
        _line(b, (0, 0), (0, 1.0))
        pts = [(1.9 * math.cos(math.radians(a)), 2.9 + 1.9 * math.sin(math.radians(a))) for a in range(180, 361, 10)]
        _fill(b, pts); _pl(b, pts, True); _line(b, (-2.6, 2.9), (2.6, 2.9)); _attdefs(b)
    if (b := nb("PL_GN_3F")) is not None:  # gniazdo 3F CEE
        _line(b, (0, 0), (0, 1.6)); _arc(b, (0, 3.5), 1.9, 180, 360)
        _line(b, (-2.6, 3.5), (2.6, 3.5))
        for dy in (0.3, 0.75, 1.2):
            _line(b, (-0.6, dy - 0.25), (0.6, dy + 0.25))
        _attdefs(b)
    if (b := nb("PL_WYP_1F")) is not None:  # wypust / puszka urządzenia 1F
        _line(b, (0, 0), (0, 0.8)); _pl(b, [(-1.7, 0.8), (1.7, 0.8), (1.7, 4.2), (-1.7, 4.2)], True)
        _fill_circle(b, (0, 2.5), 0.55); _attdefs(b)
    if (b := nb("PL_WYP_3F")) is not None:  # wypust 3F
        _line(b, (0, 0), (0, 0.8)); _pl(b, [(-2.0, 0.8), (2.0, 0.8), (2.0, 4.8), (-2.0, 4.8)], True)
        for dx in (-0.9, 0.0, 0.9):
            _line(b, (dx - 0.4, 2.2), (dx + 0.4, 3.4))
        _attdefs(b)
    if (b := nb("PL_NAPED")) is not None:  # napęd osłony M + ↑↓
        _line(b, (0, 0), (0, 0.7)); _pl(b, [(-2.2, 0.7), (2.2, 0.7), (2.2, 5.1), (-2.2, 5.1)], True)
        _fill(b, [(3.0, 4.9), (2.6, 4.1), (3.4, 4.1)]); _line(b, (3.0, 4.1), (3.0, 3.3))
        _fill(b, [(3.0, 0.9), (2.6, 1.7), (3.4, 1.7)]); _line(b, (3.0, 1.7), (3.0, 2.5)); _attdefs(b)
    # --- HVAC
    if (b := nb("PL_TS")) is not None:  # czujnik / termostat ukryty (S sterujący, P pomiarowy)
        _line(b, (0, 0), (0, 0.7)); _pl(b, [(-2.3, 0.7), (2.3, 0.7), (2.3, 5.3), (-2.3, 5.3)], True)
        _line(b, (-2.3, 5.3), (2.3, 0.7), linetype="DASHED2"); _attdefs(b)
    if (b := nb("PL_TH")) is not None:  # czujnik klimatu Modbus
        _line(b, (0, 0), (0, 0.7)); _circle(b, (0, 3.6), 2.9); _attdefs(b)
    if (b := nb("PL_TP")) is not None:  # czujnik podłogowy w rurce
        _pl(b, [(-1.4, -1.4), (1.4, -1.4), (1.4, 1.4), (-1.4, 1.4)], True, linetype="DASHED2"); _attdefs(b)
    if (b := nb("PL_BOX")) is not None:  # urządzenie / listwa / rozdzielacz (prostokąt)
        _pl(b, [(-5.2, -2.0), (5.2, -2.0), (5.2, 2.0), (-5.2, 2.0)], True); _attdefs(b)
    # --- SATEL
    if (b := nb("PL_KT")) is not None:  # kontaktron
        _pl(b, [(-1.9, -0.8), (-0.3, -0.8), (-0.3, 0.8), (-1.9, 0.8)], True)
        _pl(b, [(0.3, -0.8), (1.9, -0.8), (1.9, 0.8), (0.3, 0.8)], True)
        _fill(b, [(0.3, -0.8), (1.9, -0.8), (1.9, 0.8), (0.3, 0.8)]); _attdefs(b)
    if (b := nb("PL_PIR")) is not None:  # czujka ruchu
        _circle(b, (0, 0), 2.3); _line(b, (0, 0), (-1.6, 1.65)); _line(b, (0, 0), (1.6, 1.65))
        _arc(b, (0, 0), 1.3, 45, 135); _attdefs(b)
    if (b := nb("PL_DET")) is not None:  # czujka pożarowa
        _pl(b, [(-2.2, -2.2), (2.2, -2.2), (2.2, 2.2), (-2.2, 2.2)], True); _attdefs(b)
    if (b := nb("PL_ZA")) is not None:  # czujnik zalania
        _circle(b, (0, -0.4), 1.6)
        _pl(b, [(-1.25, 0.6), (0, 2.6), (1.25, 0.6)]); _attdefs(b)
    if (b := nb("PL_SY")) is not None:  # sygnalizator
        _pl(b, [(-0.8, -1.2), (0.6, -1.2), (2.2, -2.4), (2.2, 2.4), (0.6, 1.2), (-0.8, 1.2)], True); _attdefs(b)
    if (b := nb("PL_MAN")) is not None:  # manipulator
        _pl(b, [(-2.6, -1.9), (2.6, -1.9), (2.6, 1.9), (-2.6, 1.9)], True)
        for i in range(3):
            for j in range(2):
                _fill_circle(b, (-1.4 + 1.4 * i, -0.6 + 1.2 * j), 0.3, 12)
        _attdefs(b)
    if (b := nb("PL_KD")) is not None:  # czytnik / zamek
        _pl(b, [(-1.9, -2.4), (1.9, -2.4), (1.9, 2.4), (-1.9, 2.4)], True); _circle(b, (0, 0.6), 0.8)
        _line(b, (0, -0.2), (0, -1.6)); _attdefs(b)
    # --- LAN / AV
    if (b := nb("PL_RJ")) is not None:  # gniazdo teleinformatyczne RJ45
        _line(b, (0, 0), (0, 0.8)); _pl(b, [(-2.3, 0.8), (2.3, 0.8), (2.3, 3.8), (-2.3, 3.8)], True)
        _line(b, (-2.3, 3.8), (0, 2.3)); _line(b, (0, 2.3), (2.3, 3.8)); _attdefs(b)
    if (b := nb("PL_AP")) is not None:  # punkt dostępowy
        _circle(b, (0, 0), 2.3)
        for r in (0.7, 1.3, 1.9):
            _arc(b, (0, -0.9), r, 50, 130)
        _fill_circle(b, (0, -0.9), 0.3, 12); _attdefs(b)
    if (b := nb("PL_CAM")) is not None:  # kamera
        _pl(b, [(-2.6, -1.3), (1.2, -1.3), (1.2, 1.3), (-2.6, 1.3)], True)
        _pl(b, [(1.2, -0.6), (2.8, -1.3), (2.8, 1.3), (1.2, 0.6)], True); _attdefs(b)
    if (b := nb("PL_AU")) is not None:  # głośnik
        _pl(b, [(-1.8, -1.0), (-0.6, -1.0), (-0.6, 1.0), (-1.8, 1.0)], True)
        _pl(b, [(-0.6, -1.0), (1.6, -2.2), (1.6, 2.2), (-0.6, 1.0)], True); _attdefs(b)
    if (b := nb("PL_HD")) is not None:  # przepust HDMI / AV
        _circle(b, (0, 0), 1.9, linetype="DASHED2"); _line(b, (-1.9, 0), (1.9, 0)); _attdefs(b)
    if (b := nb("PL_ANT")) is not None:  # antena / maszt
        _line(b, (0, -2.4), (0, 1.6)); _line(b, (0, 1.6), (-1.8, 3.0)); _line(b, (0, 1.6), (1.8, 3.0))
        _line(b, (0, 1.6), (0, 3.2)); _circle(b, (0, -2.4), 0.6); _attdefs(b)
    if (b := nb("PL_FT")) is not None:  # stacja bramowa IP
        _pl(b, [(-1.8, -2.6), (1.8, -2.6), (1.8, 2.6), (-1.8, 2.6)], True); _circle(b, (0, 1.2), 0.8)
        for i in range(3):
            _line(b, (-1.1, -0.4 - i * 0.6), (1.1, -0.4 - i * 0.6))
        _attdefs(b)
    # --- teren / dach
    if (b := nb("PL_OPRAWA_OGR")) is not None:
        _cross_in_circle(b, (0, 0), 2.0); _fill_circle(b, (0, 0), 0.7, 16); _attdefs(b)
    if (b := nb("PL_SKRZ")) is not None:  # skrzynka / punkt terenowy
        _pl(b, [(-2.2, -1.6), (2.2, -1.6), (2.2, 1.6), (-2.2, 1.6)], True); _line(b, (-2.2, -1.6), (2.2, 1.6)); _attdefs(b)
    if (b := nb("PL_ZK")) is not None:  # złącze kablowo-pomiarowe
        _pl(b, [(-3.0, -2.0), (3.0, -2.0), (3.0, 2.0), (-3.0, 2.0)], True)
        _fill(b, [(-3.0, -2.0), (3.0, -2.0), (-3.0, 2.0)]); _attdefs(b)
    if (b := nb("PL_PRZEPUST")) is not None:
        _circle(b, (0, 0), 1.6); _line(b, (-1.1, -1.1), (1.1, 1.1)); _attdefs(b)
    if (b := nb("PL_PION")) is not None:
        _circle(b, (0, 0), 2.4); _line(b, (-3.4, 0), (3.4, 0)); _line(b, (0, -3.4), (0, 3.4)); _attdefs(b)
    if (b := nb("PL_USUNIETY")) is not None:  # element usunięty w rev2
        _circle(b, (0, 0), 2.6); _line(b, (-2.6, -2.6), (2.6, 2.6)); _line(b, (-2.6, 2.6), (2.6, -2.6)); _attdefs(b)
    if (b := nb("PL_UZIOM")) is not None:  # złącze kontrolne / uziom
        _line(b, (0, 1.6), (0, 0)); _line(b, (-1.8, 0), (1.8, 0)); _line(b, (-1.2, -0.6), (1.2, -0.6))
        _line(b, (-0.6, -1.2), (0.6, -1.2)); _attdefs(b)


# ======================================================================= schematy
def define_schem_blocks(doc):
    B = doc.blocks

    def nb(name):
        return None if name in B else B.new(name=name)

    # łącznik bazowy: zacisk górny (0,12), dolny (0,0), styk stały (0,8), oś (0,3.5)
    def contact(b, open_blade=True):
        _line(b, (0, 12), (0, 8)); _line(b, (0, 3.5), (0, 0))
        _line(b, (0, 3.5), (-2.3, 7.9))

    if (b := nb("S_CB")) is not None:  # wyłącznik (nadprądowy) — funkcja wyłącznika ×
        contact(b); _line(b, (-0.7, 7.3), (0.7, 8.7)); _line(b, (-0.7, 8.7), (0.7, 7.3))
        # wyzwalacz przeciążeniowo-zwarciowy
        _pl(b, [(1.6, 4.4), (3.2, 4.4), (3.2, 6.4), (1.6, 6.4)], True)
        _line(b, (-1.15, 5.7), (1.6, 5.4), linetype="DASHED2")
    if (b := nb("S_RCD")) is not None:  # wyłącznik różnicowoprądowy
        contact(b); _line(b, (-0.7, 7.3), (0.7, 8.7)); _line(b, (-0.7, 8.7), (0.7, 7.3))
        b.add_ellipse((0, 1.6), major_axis=(1.8, 0), ratio=0.38, dxfattribs={"layer": "0"})
        _line(b, (1.8, 1.6), (2.6, 1.6)); _line(b, (2.6, 1.6), (2.6, 5.6), linetype="DASHED2")
        _line(b, (2.6, 5.6), (-1.15, 5.7), linetype="DASHED2")
    if (b := nb("S_RCBO")) is not None:
        contact(b); _line(b, (-0.7, 7.3), (0.7, 8.7)); _line(b, (-0.7, 8.7), (0.7, 7.3))
        b.add_ellipse((0, 1.6), major_axis=(1.8, 0), ratio=0.38, dxfattribs={"layer": "0"})
        _line(b, (1.8, 1.6), (2.6, 1.6)); _line(b, (2.6, 1.6), (2.6, 5.6), linetype="DASHED2")
        _line(b, (2.6, 5.6), (-1.15, 5.7), linetype="DASHED2")
        _pl(b, [(3.4, 4.4), (5.0, 4.4), (5.0, 6.4), (3.4, 6.4)], True)
    if (b := nb("S_QS")) is not None:  # rozłącznik izolacyjny (odłącznik + rozłącznik)
        contact(b); _line(b, (-0.9, 8), (0.9, 8)); _circle(b, (0, 8.55), 0.5)
    if (b := nb("S_OD")) is not None:  # odłącznik / rozłącznik bezpiecznikowy
        contact(b); _line(b, (-0.9, 8), (0.9, 8))
    if (b := nb("S_FUSE")) is not None:
        _line(b, (0, 12), (0, 9)); _line(b, (0, 3), (0, 0))
        _pl(b, [(-1.0, 3), (1.0, 3), (1.0, 9), (-1.0, 9)], True); _line(b, (0, 3), (0, 9))
    if (b := nb("S_K")) is not None:  # zestyk stycznika
        contact(b); _arc(b, (0, 8.7), 0.7, 180, 360)
    if (b := nb("S_NO")) is not None:  # zestyk zwierny przekaźnika
        contact(b)
    if (b := nb("S_NC")) is not None:  # zestyk rozwierny
        _line(b, (0, 12), (0, 8)); _line(b, (0, 3.5), (0, 0)); _line(b, (0, 8), (-1.6, 8))
        _line(b, (0, 3.5), (-1.9, 8.6))
    if (b := nb("S_COIL")) is not None:  # cewka (przekaźnik / stycznik)
        _pl(b, [(-3, -1.6), (3, -1.6), (3, 1.6), (-3, 1.6)], True); _line(b, (0, 1.6), (0, 3.2)); _line(b, (0, -1.6), (0, -3.2))
    if (b := nb("S_PRZEL")) is not None:  # przełącznik I-0-II
        _line(b, (0, 3.5), (0, 0)); _line(b, (0, 3.5), (0, 7.4))
        _line(b, (-4, 8), (-4, 12)); _line(b, (4, 8), (4, 12)); _line(b, (-4.9, 8), (-3.1, 8)); _line(b, (3.1, 8), (4.9, 8))
        _circle(b, (0, 3.5), 0.45)
    if (b := nb("S_SPD")) is not None:  # ogranicznik przepięć
        _line(b, (0, 12), (0, 9)); _pl(b, [(-1.6, 3), (1.6, 3), (1.6, 9), (-1.6, 9)], True)
        _pl(b, [(0.0, 8.3), (-0.8, 6.2), (0.8, 5.8), (0.0, 3.7)])
        _fill(b, [(0, 3.4), (-0.5, 4.4), (0.5, 4.2)]); _line(b, (0, 3), (0, 0))
    if (b := nb("S_KWH")) is not None:  # licznik energii
        _line(b, (0, 12), (0, 9)); _pl(b, [(-4, 3), (4, 3), (4, 9), (-4, 9)], True); _line(b, (0, 3), (0, 0))
    if (b := nb("S_CT")) is not None:  # przekładnik prądowy (na linii)
        _line(b, (0, 12), (0, 0)); _circle(b, (0, 6), 1.6)
    if (b := nb("S_EARTH")) is not None:
        _line(b, (0, 0), (0, -2)); _line(b, (-2.4, -2), (2.4, -2)); _line(b, (-1.6, -2.8), (1.6, -2.8))
        _line(b, (-0.8, -3.6), (0.8, -3.6))
    if (b := nb("S_LAMP")) is not None:
        _line(b, (0, 0), (0, -1.0)); _cross_in_circle(b, (0, -3.4), 2.4)
    if (b := nb("S_GN")) is not None:  # gniazdo jako odbiornik
        _line(b, (0, 0), (0, -1.5)); _arc(b, (0, -3.6), 2.1, 0, 180); _line(b, (-2.9, -3.6), (2.9, -3.6))
    if (b := nb("S_M")) is not None:  # silnik
        _line(b, (0, 0), (0, -1.0)); _circle(b, (0, -4.2), 3.2)
    if (b := nb("S_R")) is not None:  # grzejnik / odbiornik rezystancyjny
        _line(b, (0, 0), (0, -1.0)); _pl(b, [(-2.4, -1.0), (2.4, -1.0), (2.4, -7.0), (-2.4, -7.0)], True)
        for i in range(3):
            _line(b, (-1.6, -2.4 - i * 1.6), (1.6, -2.4 - i * 1.6))
    if (b := nb("S_ODB")) is not None:  # odbiornik ogólny / urządzenie
        _line(b, (0, 0), (0, -1.0)); _pl(b, [(-3.0, -1.0), (3.0, -1.0), (3.0, -6.0), (-3.0, -6.0)], True)
    if (b := nb("S_ROZDZ")) is not None:  # podrozdzielnica (odbiór)
        _line(b, (0, 0), (0, -1.0)); _pl(b, [(-3.4, -1.0), (3.4, -1.0), (3.4, -6.6), (-3.4, -6.6)], True)
        _fill(b, [(-3.4, -6.6), (3.4, -6.6), (3.4, -1.0)])
    if (b := nb("S_INV")) is not None:  # falownik / przekształtnik ~/=
        _pl(b, [(-6, -6), (6, -6), (6, 6), (-6, 6)], True); _line(b, (-6, -6), (6, 6))
        _arc(b, (2.2, -2.8), 0.9, 0, 180); _arc(b, (4.0, -2.8), 0.9, 180, 360)
        _line(b, (-4.4, 3.6), (-1.6, 3.6)); _line(b, (-4.4, 2.6), (-1.6, 2.6))
    if (b := nb("S_PSU")) is not None:  # zasilacz AC/DC
        _pl(b, [(-4, -4), (4, -4), (4, 4), (-4, 4)], True); _line(b, (-4, -4), (4, 4))
        _arc(b, (-2.3, 2.3), 0.6, 0, 180); _arc(b, (-1.1, 2.3), 0.6, 180, 360)
        _line(b, (1.1, -2.0), (3.0, -2.0)); _line(b, (1.1, -2.8), (3.0, -2.8))
    if (b := nb("S_BAT")) is not None:
        _line(b, (0, 5), (0, 1.2)); _line(b, (-3, 1.2), (3, 1.2)); _line(b, (-1.6, 0.2), (1.6, 0.2))
        _line(b, (-3, -0.8), (3, -0.8)); _line(b, (-1.6, -1.8), (1.6, -1.8)); _line(b, (0, -1.8), (0, -5))
    if (b := nb("S_PV")) is not None:
        _pl(b, [(-5, -4), (5, -4), (5, 4), (-5, 4)], True); _line(b, (-5, -4), (5, 4))
        for dx in (-3.5, -1.5):
            _line(b, (dx, 7.5), (dx + 1.6, 5.2)); _fill(b, [(dx + 1.9, 4.7), (dx + 1.0, 5.3), (dx + 1.7, 5.8)])
    if (b := nb("S_GEN")) is not None:
        _circle(b, (0, 0), 4.2)
    if (b := nb("S_WTYK")) is not None:  # wtyk / gniazdo wtyczkowe (wejście agregatu)
        _line(b, (0, 12), (0, 7.2)); _arc(b, (0, 5.1), 2.1, 180, 360); _line(b, (-2.1, 5.1), (2.1, 5.1))
        _pl(b, [(-1.2, 4.3), (1.2, 4.3), (1.2, 2.2), (-1.2, 2.2)], True); _line(b, (0, 2.2), (0, 0))
    if (b := nb("S_PWP")) is not None:  # przycisk PWP + cewka wybijakowa
        _pl(b, [(-3, -3), (3, -3), (3, 3), (-3, 3)], True); _circle(b, (0, 0), 1.6)
    if (b := nb("S_ZACISK")) is not None:
        _circle(b, (0, 0), 0.6)
    if (b := nb("S_KROPKA")) is not None:
        _fill_circle(b, (0, 0), 0.55, 12)
