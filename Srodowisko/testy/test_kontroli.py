# -*- coding: utf-8 -*-
"""Test samych kontroli: celowe błędy wstawiane w pamięci lub na kopii pliku muszą zostać wykryte. Danych projektu nie zmienia. Kod 1, gdy kontrola coś przeoczy.
Historyczny: bada silnik układu P2 zastąpionego przez PT02/PT03 i wymaga dokumentów z archiwum. Nie należy do kontroli wydania PT03."""
import copy
import sys
import tempfile
from pathlib import Path

S = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(S / "narzedzia"))
if "--pd09" in sys.argv:
    import os
    os.chdir(S.parent)
    sys.path.insert(0,str(S / "narzedzia" / "pd9"))
    from pakiet import regresja
    regresja()
    sys.exit(0)
if "--pd07" in sys.argv:
    from pd7.reguly import regresja
    regresja()
    sys.exit(0)
if "--pd06" in sys.argv:
    from pd6.reguly import regresja
    regresja()
    sys.exit(0)
if "--pd05" in sys.argv:
    from pd5.reguly_pd import regresja, kontroluj
    import json
    regresja()
    kontroluj(json.loads((S.parent / "Poddasze PD05/Model_PD05.json").read_text("utf8")))
    sys.exit(0)
if "--pd04" in sys.argv:
    from pd4.reguly_pd import regresja, kontroluj
    import json
    regresja()
    kontroluj(json.loads((S.parent / "Poddasze PD04/Model_PD04.json").read_text("utf8")))
    sys.exit(0)
if "--pd03" in sys.argv:
    from pd3.reguly_pd import regresja, kontroluj
    import json
    regresja()
    kontroluj(json.loads((S.parent / "Poddasze PD03/Model_PD03.json").read_text("utf8")))
    sys.exit(0)
if "--pd02" in sys.argv:
    from pd2.reguly_pd import regresja, kontroluj
    import json
    regresja()
    kontroluj(json.loads((S.parent / "Poddasze PD02/Model_PD02.json").read_text("utf8")))
    sys.exit(0)
try:
    from pd.reguly_pd import regresja
except ModuleNotFoundError:
    print("PD01: kod w archiwum, regresja pominięta")   # poddasze sprawdzają test_pd10 i test_pd11
else:
    regresja()
if "--pd01" in sys.argv:
    sys.exit(0)
import ezdxf
import yaml

import automatyka as A
import kontrola_rysunkow as KR
from bagnowka import kinematyka, kontrola as K, sciezki as SC, zabudowa
from bagnowka.model import Model
from bagnowka.scenariusze import Scenariusze

W = []


def pr(n, wyk):
    W.append(bool(wyk))
    print(f"{'OK' if wyk else 'PRZEOCZONO':<11}{n}", flush=True)


def ust(i, g, id, **k):
    next(x for x in i[g] if x["id"] == id).update(k)


# ------------------------------------------------------------ automatyka
sp = yaml.safe_load((SC.DANE / "sprzet_automatyki.yaml").read_text(encoding="utf-8"))


def auto(f):
    m = Model()
    m.inst = copy.deepcopy(m.inst)
    f(m.inst)
    return [x for x in A.kontrole(m, A.przydzial(m.inst), sp) if x[-1] != "OK"]


pr("dane bez zmian: brak fałszywych alarmów (automatyka)", not auto(lambda i: None))
pr("lampa ściemniana na przekaźniku", auto(lambda i: ust(i, "oprawy", "Ku2", ster="IO1.DO01 (Ku1)")))
pr("różne poziomy sceny na jednym kanale", auto(lambda i: i["sceny"]["Kolacja"].update(S1a=.3, S1b=.4)))
pr("regulacja barwy na jednym kanale", auto(lambda i: ust(i, "led", "S4", ster="PWM2.CH3 (C)")))
pr("klawisz z adresem innego klawisza", auto(lambda i: ust(i, "punkty", "KL10", ster="k1→IO1.DI05; k2→PWM1.IN1")))
pr("oprawa w złym obwodzie", auto(lambda i: ust(i, "led", "S3", obwod="RA-Q03")))


# ------------------------------------------------------------ koordynacja
def kon(f):
    m = Model()
    m.inst, m.wy = copy.deepcopy(m.inst), copy.deepcopy(m.wy)
    f(m)
    return {(q["kat"], q["id"]) for q in K.Kontrola(m).wszystko() if q["wynik"] == "BŁĄD"}


def mebel(m, id, dx, dy):
    q = next(x for x in m.wy if x["id"] == id)
    q["xy"] = [q["xy"][0] + dx, q["xy"][1] + dy]


ZNANE = {("scenariusze", "2")}                                                  # zakupy do spiżarni 73,5 cm przy wymaganych 75 — do decyzji o otworze D4 84 cm (wariant D)
pr("dane bez zmian: tylko znany błąd scenariusza 2 (koordynacja)", kon(lambda m: None) == ZNANE)
pr("otwór D4 84 cm usuwa błąd scenariusza 2", not {s["nr"] for s in Scenariusze(Model(wariant="W2+D")).wszystkie() if s["wynik"] == "BŁĄD"})
pr("stół wsunięty w półwysep", kon(lambda m: mebel(m, "J-STOL", -1600, 0)))
pr("czujka 20 cm od oprawy", kon(lambda m: ust(m.inst, "punkty", "DET04", xy=[4400, -10070])))
pr("czujnik temperatury przy kominku", kon(lambda m: ust(m.inst, "punkty", "TS08", xy=[13445, -12700])))

pr("ekspres i czajnik na jednym obwodzie", ("elektryka", "RA-Q24") in kon(lambda m: ust(m.inst, "punkty", "GN80", obwod="RA-Q24")))


def bez_blendy(m):
    m.zb = copy.deepcopy(m.zb)
    m.zb["ciagi"]["KD"]["blendy"] = []


def bez_formatki():
    """Płyta jest w modelu, a nie ma jej w rozkroju (tak brakowało listew skośnych pod schodami)."""
    c = Model().ciagi
    c["ZS"].formatki = [f for f in c["ZS"].formatki if f["element"] != "listwa skośna"]
    return zabudowa.rozkroj_a_model(c)


pr("płyta z modelu pominięta w rozkroju", bez_formatki())


def plyta_robota(m):
    m.zb = copy.deepcopy(m.zb)
    next(q for q in m.zb["ciagi"]["ZS"]["panele"] if q["id"] == "ZS-PL")["x"] = [955, 1570]


def pion_w_drzwiach():
    """Kopia danych z pionem S1 w położeniu z PW IS."""
    import shutil
    d = Path(tempfile.mkdtemp()) / "dane"
    shutil.copytree(SC.DANE, d)
    b = (d / "budynek.yaml").read_text(encoding="utf-8")
    assert b.count("obudowa: [2785, -8725, 3260, -8575], obudowa_z: [2800, 3000]") == 1
    (d / "budynek.yaml").write_text(b.replace("obudowa: [2785, -8725, 3260, -8575], obudowa_z: [2800, 3000]", "obudowa: [5300, -8825, 5650, -8600], obudowa_z: [0, 2350]"), encoding="utf-8")
    stare, SC.DANE = SC.DANE, d
    try:
        k = K.Kontrola(Model())
        k.wyn = []
        k.swiatlo_drzwi()
        return k.wyn[0]["wynik"] == "BŁĄD"
    finally:
        SC.DANE = stare


pr("otwarta szczelina w narożu zabudowy", ("zabudowy", "szczeliny") in kon(bez_blendy))
pr("płyta stacji robota szersza niż przerwa w cokole", ("koordynacja", "garaż robota") in kon(plyta_robota))
pr("pion w świetle drzwi (PW IS: S1 w otworze D4)", pion_w_drzwiach())


def kratka(m):
    m.zb = copy.deepcopy(m.zb)
    next(q for q in m.zb["ciagi"]["ZS"]["panele"] if q["id"] == "KB-KR")["y"] = [-1060, -1053]


pr("kratka wisząca przed cokołem", ("zabudowy", "panele") in kon(kratka))


# ------------------------------------------------------------ otwieranie frontów
def otw(f):
    return {w["id"] for w in kinematyka.sprawdz(Model(nadpisz=f)) if w["kolizje"]}


pr("fronty bez zmian: brak fałszywych alarmów", not otw(None))
pr("lodówka bez luzu bocznego i za głęboko — drzwi o boczek", "K-LOD" in otw(lambda m: mebel(m, "K-LOD", -95, 200)))


def zawias_zach(m):
    m.zb = copy.deepcopy(m.zb)
    next(q for q in m.zb["ciagi"]["KB"]["moduly"] if q["id"] == "KB-2")["drzwi"] = {"z": [10, 2200], "zawias": "L", "do_srodka": False, "grub": 40, "kat": 150}


def drzwi_p2(m):
    """Drzwi spiżarni i tablet jak w P2: skrzydło odstawiane na 150° przed zabudowę po prawej."""
    m.zb = copy.deepcopy(m.zb)
    next(q for q in m.zb["ciagi"]["KB"]["moduly"] if q["id"] == "KB-2")["drzwi"] = {"z": [10, 2200], "zawias": "P", "do_srodka": False, "grub": 40, "kat": 150}


def lodowka_prawa(m):
    next(q for q in m.wy if q["id"] == "K-LOD")["par"] = {"zawias": "P"}


pr("drzwi spiżarni z zawiasem przy lodówce — kolizja", "KB-2" in otw(zawias_zach))
pr("zawias lodówki z prawej — wejście do kuchni poniżej 55 cm", dict(kinematyka.przejscia(Model(nadpisz=lodowka_prawa)))["drzwi lodówki otwarte 90°"] < 55 < dict(kinematyka.przejscia(Model()))["drzwi lodówki otwarte 90°"])
pr("przyciski za otwartymi drzwiami spiżarni", max(u for _, u in kinematyka.przyciski(Model(nadpisz=drzwi_p2))) > 5)                 # próg jak w kinematyka_kuchni.py

pr("wariant W3 bez zmian: tylko znany błąd scenariusza 2", {(q["kat"], q["id"]) for q in K.Kontrola(Model(wariant="W3")).wszystko() if q["wynik"] == "BŁĄD"} == ZNANE)


# ------------------------------------------------------------ scenariusze rodzinne (P3 §9)
def zle(m):
    return {s["nr"] for s in Scenariusze(m).wszystkie() if s["wynik"] == "BŁĄD"}


ARCH = SC.PROJEKT / "_archiwum" / "Pilotaz_P2_2026-12-13_dane_i_generatory" / "dane"
pr("układ P2 (W1) odrzucony przez scenariusze", {1, 3, 5, 6, 11} <= zle(Model(dane=ARCH, wariant="W1")))
pr("zwykły piekarnik z klapą w nowym miejscu blokuje wejście", 1 in zle(Model(nadpisz=lambda m: next(q for q in m.wy if q["id"] == "K-PIEK").update(typ="AGD-PIEK-60"))))
pr("stół wsunięty w pas robota", 11 in zle(Model(nadpisz=lambda m: [mebel(m, i, -600, 0) for i in ("J-STOL", "J-KRZ1", "J-KRZ4")])))

# ------------------------------------------------------------ rysunki (na kopii w katalogu tymczasowym)
TMP = Path(tempfile.mkdtemp())


def rys(f):
    d = ezdxf.readfile(SC.WYJ["dxf"] / "P3-02.dxf")
    f(d)
    p = TMP / "P3-02.dxf"
    d.saveas(p)
    return {k for k, _ in KR.sprawdz(p)[0]}


def przesun_wymiar(d):
    e = min(d.modelspace().query("DIMENSION"), key=lambda q: abs(q.get_measurement() - 1297))      # przejście blat – półwysep: wokół brak innych krawędzi
    q = e.dxf.defpoint2
    e.dxf.defpoint2 = (q.x + 61, q.y + 61, 0)


def powiel_napis(d):
    m = d.modelspace()
    m.add_entity(next(x for x in m.query("TEXT") if len(x.dxf.text) > 5).copy())


pr("rysunek bez zmian: brak fałszywych alarmów", not rys(lambda d: None))
pr("wymiar przesunięty o 61 mm", "wymiar poza krawędzią" in rys(przesun_wymiar))
pr("napis na napisie", "napis na napisie" in rys(powiel_napis))
pr("element na warstwie 0", "warstwa 0" in rys(lambda d: d.modelspace().add_line((3000, -11000), (3500, -11000))))


def obraz_na_tabelce(d):
    l = next(x for x in d.layouts if x.name != "Model")
    l.add_image(d.add_image_def(filename="x.png", size_in_pixel=(100, 100)), insert=(450, 30), size_in_units=(60, 60), dxfattribs={"layer": "X-OBRAZ"})


pr("obraz na tabelce", "obraz na tabelce" in rys(obraz_na_tabelce))
pr("wymiar nadpisany ręcznie", "wymiar nadpisany" in rys(lambda d: d.modelspace().query("DIMENSION").first.dxf.set("text", "120")))
print(f"test kontroli: {sum(W)}/{len(W)}")
sys.exit(0 if all(W) else 1)
