# -*- coding: utf-8 -*-
"""P-280: każde urządzenie RS-485 ma jeden moduł boneIO, adres zgodny z punktem, bez bramek GW."""
import json
import re
from pathlib import Path

import yaml

R = Path(__file__).resolve().parents[2]
czyt = lambda p: yaml.safe_load((R / p).read_text('utf8'))
T = czyt('01_Baza_Domu/instalacje/telemetria.yaml')
P = json.loads((R / '01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
PODD = {k: v for f in (R / '02_Kondygnacje/02_Poddasze').glob('2.0*/pokoj.yaml') for k, v in yaml.safe_load(f.read_text('utf8'))['punkty'].items()}


def test_jeden_modul_i_limit():
    u = [k for m in T['rs485'].values() for k in m]
    assert len(u) == len(set(u))
    assert all(len(m) <= T['max_urzadzen_na_modul'] for m in T['rs485'].values())
    moduly = {r['modul'] for r in czyt('01_Baza_Domu/instalacje/elektryka_sh.yaml')['smarthome_pt02']}
    assert all(m in moduly for m in T['rs485'] if not m.startswith('RP1'))
    assert not moduly & set(T['usuniete'])


def test_dlugosc_magistrali():
    """P-282: przelotowo, każdy kabel poza ostatnim liczony tam i z powrotem."""
    for m, u in T['rs485'].items():
        d = [T['dlugosci_m'][k] for k, v in u.items() if v[0] != 'w szafie']
        assert not d or 2 * sum(d) - max(d) <= T['max_magistrala_m'], (m, d)


def test_dlugosc_wg_rzutu():
    """P-283: długość kabla nie mniejsza niż droga po osiach na rzucie; po przeniesieniu punktu trzeba ją przeliczyć."""
    szafy = {'RG': (460, -7880), 'R-AUT': (460, -7410), 'RPral': tuple(P['PS24-RPral'][2:4])}
    for m, u in T['rs485'].items():
        s = szafy.get(m.split('/')[0])
        for k in u:
            if s and k in P and k in T['dlugosci_m']:
                d = (abs(P[k][2] - s[0]) + abs(P[k][3] - s[1])) / 1000
                assert T['dlugosci_m'][k] >= d, (k, T['dlugosci_m'][k], d)


def test_strefy_podlogowki():
    """P-283: pełne pary COM wolne, 20 % rezerwy wyjść (P-285), 8 wejść NTC, każda strefa i siłownik ma sterowanie."""
    import sys
    sys.path.insert(0, str(R / 'Srodowisko/narzedzia/pt2'))
    import adresy
    zaj = set(adresy.przydzial(P))
    zaj |= {c for k, v in PODD.items() for c in adresy.kanaly(v.get('ster'), 'RP1')}
    petle = [q['listwa'] for q in czyt('01_Baza_Domu/instalacje/ogrzewanie_co.yaml')['ogrzewanie'].values() if q['listwa'].startswith('LS')]
    Z = T['zestaw_strefowy']
    for ls, s in T['strefy_ogrzewania'].items():
        szafa, m = s['modul'].split('/')
        do = {int(x[2:]) for x in [*s['wyjscia'].values(), *s['wolne']]}
        assert len(do) % 2 == 0 and min(do) % 2 == 1 and do == set(range(min(do), max(do) + 1)), ls
        moje = {int(x[2:]) for x in s['wyjscia'].values()}
        assert {n for a, b, r, n in zaj if (a, b, r) == (szafa, m, 'DO')} & do == moje, ls
        assert sum((a, b, r) == (szafa, m, 'DO') for a, b, r, _ in zaj) <= .8 * 32, ls
        assert len(s['wejscia']) <= Z['modul_ntc']['wejsc'], ls
        assert all(k in P or k in PODD for k in s['wejscia']), ls
        assert ls in T['rs485'][s['modul']], ls
        assert s['silowniki'] * Z['silownik']['W'] + 1 <= .7 * Z['zasilacz']['W'], ls
        if ls != 'LS03':
            uz = [x.split('.')[1] for x in petle if x.startswith(ls)]
            assert set(uz) == set(s['wyjscia']) and len(uz) == s['silowniki'], (ls, uz)


def test_punkty_zgodne():
    for m, urz in T['rs485'].items():
        for k in urz:
            ster = P[k][5] if k in P else PODD[k]['ster'] if k in PODD else None
            assert ster is None and k == 'LM01' or f'{m} RS-485' in ster, (k, m, ster)


def test_komfort_podlogi():
    """P-297: każdy czujnik podłogowy ma strefę, w której naprawdę jest wpięty, i próg poniżej granicy normy."""
    K, S = T['komfort_podlogi']['strefy'], T['strefy_ogrzewania']
    assert set(K) == {w for s in S.values() for w in s['wejscia'] if w.startswith('TP')}
    for k, (strefa, prog, nadmiar) in K.items():
        ls, z = strefa.split('.')
        assert k in S[ls]['wejscia'] and z in S[ls]['wyjscia'], k
        assert 22 <= prog <= 28 and 0 < nadmiar <= 2, k


def test_alarm():
    """P-288…P-293: jeden manipulator, dym w każdej sypialni, linie i kable bez powtórzeń, usunięte punkty nie wracają."""
    W = {**{k: (v[0], v[5], v[7], v[8]) for k, v in P.items()}, **{k: (None, v['ster'], v['kabel'][0], v['funkcja']) for k, v in PODD.items()}}
    assert [k for k in W if k.startswith('MAN')] == ['MAN01']
    assert not {'MW6', 'BR02', 'CZ-PD6', 'MAN02'} & set(W)
    dym = {k: v[2:4] for k, v in P.items() if k.startswith('DET') and 'tryb dym' in v[8]}
    assert {P[k][0] for k in dym} >= {'1.02', '1.04', '1.07', '1.09', '1.14'}
    assert {'DET05', 'DET11', 'DET12', 'DET13'} <= set(PODD)
    assert 'dym' not in P['DET14'][8].lower() and P['DET14'][4] == 1500
    linie = [m for k, v in W.items() for m in re.findall(r'^Z\d+', str(v[1]))]
    assert len(linie) == len(set(linie)), sorted(linie)
    sat = [v[2] for k, v in W.items() if re.match(r'(PIR0[1-7]|DET|KT|OKD|SY|ZA)', k)]
    assert len(sat) == len(set(sat)), sorted(sat)


def test_obecnosc():
    """P-298: czujniki świateł wchodzą do SATEL, boneIO dostaje kopię z INT-IORS; w łazienkach tylko mikrofalowe czujniki obecności."""
    W = {**{k: (v[0], v[5], v[8]) for k, v in P.items()}, **{k: (None, v['ster'], v['funkcja']) for k, v in PODD.items()}}
    cz = [k for k in W if re.fullmatch(r'(MW|CZ|PNO)\d+|PIR08', k)]
    assert len(cz) == 16
    for k in cz:
        assert re.match(r'Z(8[1-9]|9\d|100) → INT-IORS → .*(DI|IN)\d', W[k][1]), (k, W[k][1])
    for k in ('MW3', 'MW4', 'MW7'):
        assert 'obecności mikrofalowy' in W[k][2], k


def test_bez_bramek():
    for k, s in [(k, v[5]) for k, v in P.items()] + [(k, v.get('ster')) for k, v in PODD.items()]:
        assert not re.search(r'\bGW-', str(s)), (k, s)


def test_kamery_i_swiatlo_ogrodu():
    """P-300…P-302: kamery widzą wejście i taras, przewierty pod wieńcem, każda grupa światła ma sposób włączania."""
    import copy
    import kamery
    p, k = kamery.dane()
    assert kamery.kontrola(p, k)[0] == []
    zle = copy.deepcopy(p)
    zle["CAM02"][2:5] = [17820, -3400, 2800]                 # położenie sprzed P-300
    e = " ".join(kamery.kontrola(zle, k)[0])
    assert "drzwi wejściowe" in e and "wieniec" in e and "licu" in e
    for bez, okno in (("CAM08", "okno gabinetu od ulicy"), ("CAM09", "okno kuchni"), ("CAM10", "okno 2.02")):     # P-310
        mniej = copy.deepcopy(k)
        mniej["pola"][bez]["kat"] = 1
        assert okno in " ".join(kamery.kontrola(p, mniej)[0])
    import e6_osw as O
    import teren_dom as TD
    T, _ = TD.wczytaj()
    s = T["elektryka"]["oswietlenie_sterowanie"]
    uzyte = {g for v in (s["samo"], s["ruch"], s["brama"]) for g in v["grupy"]} | {g for v in s["KL-T"].values() for g in v}
    assert uzyte == set(O.GROUPS)
    sc = {n: set(d) for n, _, d in O.SCENES}
    assert set(s["samo"]["grupy"]) == sc["Zmierzch"] and set(s["ruch"]["grupy"]) == sc["Noc"] and set(s["brama"]["grupy"]) == sc["Powrót"]
    assert all(set(s["KL-T"][n]) == sc[n] for n in ("Kolacja", "Ogród", "Przyjęcie"))
    assert tuple(p["PIR09"][2:4]) == tuple(O.CZUJKA["xy"]) and s["ruch"]["czujka"] == O.CZUJKA["id"]


def test_deszczowka_i_pompa():
    """P-305, P-306: skrzynki mieszczą deszcz 5-letni przy pełnym zbiorniku, pompa ma 0,5 bar zapasu."""
    import e6
    import e6_naw
    potrzeba, pojemnosc = e6.rain_store()
    assert pojemnosc >= potrzeba[5]
    assert all(r["ok"] for r in e6_naw.sections()[0])


def test_przewiert_kamery_wychodzi_w_pokoju():
    import copy
    import kamery
    p, k = kamery.dane()
    zle = copy.deepcopy(p)
    zle["CAM08"][2] = 17850                                # w grubości ściany wschodniej
    assert "nie wychodzi do pomieszczenia" in " ".join(kamery.kontrola(zle, k)[0])


def test_woda_ogrodowa():
    """P-308, P-309, P-311: ogród bez wody z domu poza ZO2 i ZG-BR, uzupełnianie z dwoma niezależnymi zabezpieczeniami, sekcje w pętlach."""
    import e6
    import e6_naw
    import teren_dom as TD
    T, _ = TD.wczytaj()
    W, E = T["wod_kan"], T["elektryka"]
    assert "DOL" not in W["punkty"] and set(e6.ZO) == {"ZO2", "ZO3"} and "studnia" in W["punkty"]["ZO3"]["rodzaj"]
    assert all(ok for *_, ok in e6.well_check())
    assert "DO12" in E["punkty"]["ST-P"]["sterowanie"] and "ADC" in E["punkty"]["DZ-L"]["sterowanie"] and "DI07" in E["punkty"]["DZ-S"]["sterowanie"]
    hs = e6_naw.build()
    for s in ("S1", "S2", "S5"):
        a, b = (e6_naw.siec(s, hs, o)[0] for o in (False, True))
        assert max(a.values()) - min(a.values()) <= 0.01 and max(a.values()) - min(a.values()) < max(b.values()) - min(b.values())
    for s in ("S1", "S2", "S5"):                         # trawnik w zamkniętych pętlach
        p = e6_naw.mains()[s]
        assert p[1][0] == p[1][-1] == p[0][-1], s
    assert "AU05" not in yaml_punkty() and yaml_punkty()["AU04"][10] == "P-311"


def test_petle_i_zraszacze(monkeypatch):
    """P-312, P-314: rury poza podjazdem, sekcje w granicach studni, równy opad, zraszacze na krawędzi i w dozwolonych łukach."""
    import math
    import e6_naw as N
    hs = N.build()
    secs, ev, _ = N.sections(hs)
    assert N.kontrola_rur() == [] and all(N.allowed(h) for h in hs)
    assert max(r["q"] for r in secs) <= N.WELL_Q and N.PUMP_Q >= 1.2 * max(r["q"] for r in secs)
    assert all(cu > 0.85 and du >= 0.8 and mn >= 0.5 * sr for _, _, sr, cu, du, mn in ev), ev
    assert min(math.dist(a["xy"], b["xy"]) for a in hs for b in hs if a is not b) >= 750
    assert N.bilans_zrodla(secs, 0.5)[0] > 1.0 and N.bilans_zrodla(secs, 0.1)[0] < 1.0
    zle = N.mains()
    zle["S3"].append([(9500, 2150), (3000, 900)])                                # rura przez podjazd
    monkeypatch.setattr(N, "mains", lambda: zle)
    assert any("podjazd" in e for e in N.kontrola_rur())
    monkeypatch.undo()
    assert {h["arc"] for h in hs} == {90, 180, 270}
    assert sum(N.poza_dozwolonym(h) for h in hs) < 1e-3                          # m² zasięgu na nawierzchni, domu i u sąsiada
    assert not N.allowed(N.H("S1", -1480, -9000, 180, 200, 3.0)) and not N.allowed(N.H("S2", 9200, -29390, 90, 180, 7.0))
    for r in N.kroplowanie():                                                    # ruszty zamknięte, wpięte, jeden spójny układ
        from shapely.ops import unary_union
        g = unary_union([l.buffer(3) for l in r["linie"] + r["slepe"]])
        assert g.geom_type == "Polygon" and not g.intersects(__import__("e6").ROBOT), r["nazwa"]
        assert any(n == r["nazwa"] for _, n, _ in N.wpiecia())


def yaml_punkty():
    import json
    from pathlib import Path
    return json.loads((Path(__file__).resolve().parents[1] / "dane/punkty_parter_baza.json").read_text("utf8"))["punkty"]
