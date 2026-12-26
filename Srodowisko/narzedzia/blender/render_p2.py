# -*- coding: utf-8 -*-
"""Wizualizacje P2 (kuchnia, spiżarnia, schody) — Cycles. Silnik i materiały z render_kuchnia.py; kamery wspólne dla W1 i W2.
blender -b --factory-startup -P render_p2.py -- <scena_X> <katalog> <V01,…> [--s próbki] [--w szerokość] [--nazwa plik] [--blend plik] [--szybko]"""
import sys
from pathlib import Path

_zk = Path(__file__).resolve().parent / "render_kuchnia.py"
exec(compile(_zk.read_text(encoding="utf-8").rsplit("\nmain()", 1)[0].replace("Path(__file__)", "_zk"), str(_zk), "exec"), globals())

# kod: (opis, oko, cel, ogniskowa, pora, scena, proporcja, EV)
WIDOKI.clear()
WIDOKI.update({
    "C1": ("Porównanie: wejście do kuchni od jadalni", (7900, -10280, 1500), (3300, -11500, 1050), 21, "dzien", None, 1.6, .45),
    "C2": ("Porównanie: półwysep od stołu", (7350, -12250, 1400), (4900, -12250, 1150), 21, "dzien", None, 1.6, .45),
    "C3": ("Porównanie: półwysep od strony zlewu", (3250, -10350, 1560), (5450, -12500, 1080), 20, "dzien", None, 1.6, .55),
    "C4": ("Porównanie: zasłona i koniec półwyspu", (6950, -11350, 1450), (5350, -13050, 1250), 24, "dzien", None, 1.25, .35),
    "V01": ("Cała kuchnia od jadalni", (11250, -11250, 1520), (4600, -10950, 1150), 25, "dzien", None, 1.78, .55),
    "V02": ("Kuchnia z zabudową pod schodami", (9900, -12900, 1500), (6000, -9900, 1180), 22, "dzien", None, 1.7, .75),
    "V03": ("Wysoka zabudowa na wprost", (6420, -12620, 1450), (6000, -9615, 1330), 18, "dzien", None, 1.9, 1.0),
    "V04": ("Kącik kawowy", (3850, -11250, 1500), (3230, -9250, 1260), 27, "dzien", "kawa", 1.3, .75),
    "V05": ("Lodówka z otwartymi drzwiami", (5000, -11750, 1520), (4020, -9700, 1150), 25, "dzien", "kawa", 1.15, .75),
    "V06": ("Wejście do spiżarni", (3980, -11000, 1500), (5420, -9620, 1180), 19, "dzien", None, 1.2, 1.0),
    "V08": ("Spiżarnia — blat L", (4760, -8790, 1600), (5700, -7250, 1180), 17, "sztuczne", None, 1.35, 1.1),
    "V09": ("Spiżarnia — regały", (5640, -7680, 1600), (3900, -8150, 1180), 17, "sztuczne", None, 1.35, 1.1),
    "V10": ("Zabudowa pod schodami", (10420, -10980, 1500), (7100, -9750, 1120), 22, "dzien", None, 1.7, 1.15),
    "V11": ("Garaż robota", (7570, -11650, 1980), (7740, -9800, 330), 27, "dzien", None, 1.25, 1.35),
    "V12": ("Zabudowa pod schodami na wprost", (6850, -12560, 1200), (7150, -9700, 1120), 21, "dzien", None, 1.7, 1.15),
    "N1": ("Wieczór — cała strefa, scena Gotowanie", (11250, -11250, 1520), (4600, -10950, 1150), 25, "wieczor", "Gotowanie", 1.78, 0.0),
    "N2": ("Wieczór — kuchnia, scena Kolacja", (7900, -10280, 1500), (3300, -11500, 1050), 21, "wieczor", "Kolacja", 1.6, 1.5),
    "E1": ("Elewacja: kącik kawowy — lodówka — spiżarnia — piekarnik — schody", (6330, -10560, 1397), (6330, 0, 1397), 7380, "elewacja", None, 2.56, .0),
    "E2": ("Elewacja spiżarni wsch.", (5560, -7920, 1400), (9000, -7920, 1400), 2000, "elewacja", None, .7, .0),
    "P1": ("Rzut z góry, ortogonalny", (6800, -10180, 2236), (6800, -10180, 0), 0, "rzut", None, 1.324, 0.0),
})
BALANS.update(N1=3300, N2=2950, V08=4150, V09=4150)
TINTA.clear()
TINTA.update(V08=-14, V09=-14)
SZER_RZUT = 9600


def swiatla_spizarni():
    """Drzwi spiżarni otwarte w dzień: czujnik CZ4 zapala Sp1 i Sp2 — tylko te oprawy, poziom względem ekspozycji dziennej."""
    op, le = info["oprawy"], info["led"]
    info["oprawy"], info["led"] = [q for q in op if q["id"] == "Sp1"], [q for q in le if q["id"].startswith("Sp2")]
    col = _swiatla0(None)
    info["oprawy"], info["led"] = op, le
    for o in col.objects:
        o.data.energy *= 4.0


def wiklina():
    """Splot koszy: dwie fale w relief i lekka zmiana tonu."""
    m = M("WIKLINA")
    g = m.poz((1, 1, 1))
    f = []
    for os_, sk in (("Z", 60), ("DIAGONAL", 44)):
        w = m.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction=os_)
        w.inputs["Scale"].default_value, w.inputs["Distortion"].default_value = sk, .6
        m.l(g, w.inputs["Vector"])
        f.append(w.outputs["Fac"])
    x = m.n("ShaderNodeMath", operation="MULTIPLY")
    m.l(f[0], x.inputs[0])
    m.l(f[1], x.inputs[1])
    k = m.rampa(x.outputs[0], [(0, lin((112, 84, 54))), (.35, lin((166, 130, 88))), (1, lin((198, 166, 122)))])
    b = m.bsdf(k, szorst=.8, wyp=x.outputs[0], wyp_s=.6, wyp_d=.003)
    m.l(b.outputs[0], m.out.inputs[0])
    return m.m


_material1 = material


def material(kod, d):
    return wiklina() if kod == "WIKLINA" else _material1(kod, d)


def elewacja(sc, kod, plik):
    """Widok ortogonalny ściany: światło równomierne, kamera przed płaszczyzną zabudowy (meble z pomieszczenia pozostają za kamerą)."""
    opis, oko, cel, szer, _p, _s, prop, ev = WIDOKI[kod]
    cam = bpy.data.cameras.new(kod)
    cam.type, cam.ortho_scale, cam.clip_start = "ORTHO", szer * MM, .001
    o = bpy.data.objects.new(kod, cam)
    e, c = Vector(oko) * MM, Vector(cel) * MM
    o.location = e
    o.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o)
    _render0_bez(sc, kod, plik, o, ev, prop)
    plik.with_suffix(".json").write_text(json.dumps(dict(srodek=[oko[0], oko[2]], szer_mm=szer, wys_mm=szer / prop)), encoding="utf-8")


_gora0 = rzut_gora


def rzut_gora():
    """Płaszczyzna cięcia +2,235 (między półkami spiżarni a nadstawkami): wypełnienia przekroju tuż pod nią."""
    _gora0()
    for o in list(bpy.data.objects):
        if o.name.startswith("poche_"):
            o.location.z = -.0128
        elif o.name.startswith(("P-Z17", "P-Z27", "P-Z37", "P-PW3", "P-PW4", "P-PN3", "P-PWA3", "P-PWA4", "P-PWB3", "P-PWB4")):
            bpy.data.objects.remove(o)


_render1 = render


def render(sc, kod, plik):
    if WIDOKI[kod][4] == "elewacja":
        return elewacja(sc, kod, plik)
    if WIDOKI[kod][4] == "rzut":
        return _render_ortho(sc, kod, plik)
    return _render1(sc, kod, plik)


def _render_ortho(sc, kod, plik):
    opis, oko, cel, *_r = WIDOKI[kod]
    prop, ev = WIDOKI[kod][6], WIDOKI[kod][7]
    cam = bpy.data.cameras.new(kod)
    cam.type, cam.ortho_scale, cam.clip_start = "ORTHO", SZER_RZUT * MM, .001
    o = bpy.data.objects.new(kod, cam)
    o.location = (oko[0] * MM, oko[1] * MM, oko[2] * MM)
    sc.collection.objects.link(o)
    _render0_bez(sc, kod, plik, o, ev, prop)
    plik.with_suffix(".json").write_text(json.dumps(dict(srodek=[oko[0], oko[1]], szer_mm=SZER_RZUT, wys_mm=SZER_RZUT / prop)), encoding="utf-8")


def swiatlo_elewacji(kod):
    """Równomierne światło rozproszone + lekki kierunek z lewej od góry; strop i ściany przed płaszczyzną usunięte."""
    for n in ("STROP", "K-O6", "K-O5", "Ku2", "J1", "Poz-0.5", "KOMINEK"):
        if n in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[n])
    for o in list(bpy.data.objects):
        if o.name.startswith(("J-", "S-", "K-HOKER", "D-M", "K-DESKA", "K-ZIOLA", "K-PLYTA", "K-OKAP", "K-Z", "K-SORT", "KA-1", "KA-2", "KA-3", "KA-4", "KA-5", "KA-COK", "KA-BL", "KA-KR", "PH_")) and o.type == "MESH":
            bpy.data.objects.remove(o)
    w = bpy.data.worlds.new("elew")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (1, .985, .96, 1), .85
    x, y, _z = WIDOKI[kod][1]
    d = bpy.data.lights.new("el", "SUN")
    d.energy, d.angle = 2.2, math.radians(20)
    o = bpy.data.objects.new("el", d)
    v = (Vector(WIDOKI[kod][2]) - Vector(WIDOKI[kod][1])).normalized()
    b = Vector((v.y, -v.x, 0))
    o.rotation_euler = (-(v * .75 + b * .35 + Vector((0, 0, -.55)))).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def main():
    WYJ.mkdir(parents=True, exist_ok=True)
    for kod in WID:
        if PLIK.stem.endswith("_zaslona"):                                   # zasłonięte okno O6: ta sama korekta dla W1 i W2
            WIDOKI[kod] = (*WIDOKI[kod][:7], WIDOKI[kod][7] + .8)
        pora, sn = WIDOKI[kod][4], WIDOKI[kod][5]
        sc, mats = scena()
        sc["zrodlo"] = "Srodowisko/dane/*.yaml → scena.py; nie edytować ręcznie"
        if pora == "rzut":
            rzut_gora()
        elif pora != "elewacja":
            otoczenie()
        dekoracje()
        if pora == "elewacja":
            swiatlo_elewacji(kod)
        else:
            swiat("wieczor" if pora == "sztuczne" else pora)
        if pora in ("wieczor", "sztuczne"):
            swiatla(sn)
        elif sn == "kawa":
            led_ku6(1.0)
            bpy.data.objects["Ku6"].data.energy *= 2.2
            if "lodowka" in PLIK.stem:                                       # światło wnętrza lodówki
                d = bpy.data.lights.new("lod", "AREA")
                d.energy, d.size, d.color = 2.4, .3, tuple(temp(5000))
                o = bpy.data.objects.new("lod", d)
                o.location = (4.23, -9.48, 1.94)
                bpy.context.scene.collection.objects.link(o)
        if pora == "dzien" and PLIK.stem in ("scena_spiz", "scena_spiz45", "scena_wszystko_otw", "scena_spizB", "scena_praca", "scena_spiz45"):
            swiatla_spizarni()
        emisja(mats, {"rzut": "makieta", "elewacja": "makieta", "sztuczne": "wieczor"}.get(pora, pora), sn if sn in ("Film", "Kolacja") else None, sn)
        render(sc, kod, WYJ / f"{arg("--nazwa", "") or kod}.png")
        if arg("--blend", ""):
            bpy.ops.file.pack_all()
            bpy.ops.wm.save_as_mainfile(filepath=arg("--blend", ""))


main()
