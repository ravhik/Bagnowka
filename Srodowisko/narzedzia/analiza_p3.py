# -*- coding: utf-8 -*-
"""Porównanie alternatyw P3 (drzwi spiżarni, piekarnik, robot, lodówka) na modelu W2 → Kontrola/alternatywy.json; z tego pliku korzystają arkusze i raport."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from shapely.geometry import box
from shapely.ops import unary_union
from bagnowka import sciezki as S
from bagnowka.model import Model
from bagnowka.scenariusze import HOL, KUCHNIA, OB_DUZY, SPIZ, Scenariusze, droga, osoba, skrzydlo
L = -9615                                            # lico frontów
DRZWI = [  # (kod, nazwa, skrzydło po otwarciu, światło przejścia [cm], uwagi)
    ("D-a", "Na zewnątrz, zawias przy piekarniku, 90°", skrzydlo((5520, L), 794, 270, 40, -1), 79, "stan przejściowy P2 — blokuje wejście"),
    ("D-b", "Na zewnątrz, odstawione na 150° (P2)", skrzydlo((5520, L), 794, 330, 40, -1), 79, "zasłania tablet, przyciski i piekarnik"),
    ("D-c", "Na zewnątrz, zawias przy lodówce, 90°", skrzydlo((4720, L), 794, 270, 40, 1), 79, "uderza w drzwi lodówki wysunięte 13,5 cm"),
    ("D-d", "Dwa skrzydła po 40 cm na zewnątrz", unary_union([box(4720, L - 397, 4760, L), box(5480, L - 397, 5520, L)]), 72, "widoczny podział w środku frontu; dwie ręce do otwarcia"),
    ("D-e", "Obrotowo-wsuwane w kieszeń (np. Hawa Concepta)", box(5480, L, 5520, -8975), 70, "w ruchu wystaje 80 cm; kieszeń 7,3 cm; skrzydło do 50 kg; najdroższe"),
    ("D-f", "Do środka, zawieszone w ścianie spiżarni (P1)", box(4720, -8840, 4760, -8046), 76, "zabiera 0,6 m² podłogi spiżarni, zasłania regał i obudowę pionu"),
    ("D-g", "Do tunelu, zawieszone w licu frontów (P3)", box(4723, -9575, 4763, -8781), 75, "skrzydło leży przy boku wnęki lodówki; w spiżarni wystaje 4 cm"),
]


def main():
    S.katalogi()
    m = Model(wariant="W2"); s = Scenariusze(m); out = {}
    baza = [g for g in s.stan()]
    sk0 = s.rzut(("KB-2", 0), 0)
    bez = lambda **k: [g for g in s.stan(**k) if not g.equals(sk0)]
    out["drzwi"] = []
    for kod, nz, g, sw, uw in DRZWI:
        a, p = droga(bez() + [g], HOL, KUCHNIA, OB_DUZY), droga(bez() + [g], KUCHNIA, SPIZ, OB_DUZY)
        wruchu = {"D-e": droga(bez() + [skrzydlo((5520, L), 794, 270, 40, -1)], HOL, KUCHNIA, OB_DUZY)[0]}.get(kod)
        piek = s.stan(piekarnik=True, osoby=[s.osoby()["piecze"]])
        kol = round(g.intersection(unary_union([box(5880, L - 420, 6480, L), box(3880, -9750, 4580, L)])).area / 1e4)
        out["drzwi"].append(dict(kod=kod, nazwa=nz, hol_kuchnia=float(a[0]), w_ruchu=None if wruchu is None else float(wruchu), kuchnia_spiz=float(p[0]), swiatlo=sw, koliduje=bool(kol > 0), uwagi=uw, obrys=[list(map(list, q.exterior.coords)) for q in getattr(g, "geoms", [g])]))
        print(kod, nz, a[0], wruchu, p[0], "koliduje z AGD" if kol else "")
    out["piekarnik"] = []
    for nz, x, kl in (("przy drzwiach spiżarni, klapa w dół (P2)", 5560, True), ("przy drzwiach spiżarni, drzwi chowane", 5560, False), ("32 cm dalej, klapa w dół", 5880, True), ("32 cm dalej, drzwi chowane (P3)", 5880, False)):
        o = s.stan() + ([box(x + 3, L - 560, x + 597, L)] if kl else [box(x + 3, L - 40, x + 597, L)])
        os_ = osoba(x + 300, L - 560 - 190 if kl else L - 360, 180)
        a, b = droga(o + [os_], HOL, KUCHNIA, OB_DUZY), droga(o, HOL, KUCHNIA, OB_DUZY)
        out["piekarnik"].append(dict(nazwa=nz, z_osoba=float(a[0]), bez_osoby=float(b[0]))); print(nz, a[0], b[0])
    Zs = m.zb["ciagi"]["ZS"]["skos"]; z = lambda x: min(2780, Zs["z0"] - Zs["spadek"] * (x - 5520))
    g = unary_union(s.krz + [s.stol] + [h for h, _ in s.hok]); zaj = unary_union([g] + [h for h in s.stan(jedza=True)[len(s.baza) + 1:]])
    out["robot"] = []
    for nz, x0, x1, gl, uw in (("pod piekarnikiem / przy drzwiach spiżarni", 5880, 6480, 60, "za płytko: stacja z robotem potrzebuje ok. 73 cm"), ("między piekarnikiem a szafą (P3)", 6480, 7080, 104, "wyjazd w osi pasa między hokerami a stołem"),
                               ("naprzeciw środkowego krzesła (P2)", 7480, 8080, 104, "wyjazd między krzesła"), ("niski koniec schodów", 8280, 8880, 104, "front 50–90 cm: brak miejsca na stację 56 cm i jej obsługę; wyjazd między krzesła")):
        c = (x0 + x1) / 2
        q = g.intersection(box(c - 210, -13100, c + 210, L - 1)); w = round((L - (q.bounds[3] if not q.is_empty else -13100)) / 10)
        out["robot"].append(dict(nazwa=nz, x=[x0, x1], wys_min=round(z(x1) / 10), glebokosc=gl, pas=w, uwagi=uw)); print(nz, round(z(x1) / 10), gl, w)
    mL = Model(wariant="W2+L"); sL = Scenariusze(mL); rL = sL.wszystkie()[4]["cm"]; r0 = s.wszystkie()[4]["cm"]
    sD = Scenariusze(Model(wariant="W2+D")).wszystkie(); s0 = s.wszystkie()
    out["otwor"] = {str(q["nr"]): [a_["cm"], q["cm"]] for a_, q in zip(s0, sD)}; print("otwór 80 / 84:", out["otwor"])
    d = lambda sc: float(droga(sc.stan(lodowka=True), HOL, KUCHNIA, OB_DUZY)[0])
    out["lodowka"] = dict(wystaje=[13.5, 3.0], poranek=[r0, rL], drzwi_otwarte=[d(s), d(sL)]); print(out["lodowka"])
    (S.WYJ["qa"] / "alternatywy.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
