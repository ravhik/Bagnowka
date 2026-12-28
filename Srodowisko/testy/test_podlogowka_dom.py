"""Podłogówka i trasy całego domu oraz komplet dokumentów pokoi. Uruchomienie: python -X utf8 test_podlogowka_dom.py (ok. 30 s)."""
import sys
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Srodowisko/narzedzia/pt2"))
import cad_instalacje_dom as C  # noqa: E402
import cad_pion_s1 as S1  # noqa: E402
import petla_obrys as PO  # noqa: E402
import podlogowka_dom as M  # noqa: E402
from shapely.geometry import LineString  # noqa: E402

# P-184, P-265: w tych pokojach inwestor przyjął moc samej podłogi, bez dogrzewania — inne błędy są niedopuszczalne
OCZEKUJE = {p for k in (0, 1) for p in M.model(k).D["moc_przyjeta"]}


class Podlogowka(unittest.TestCase):
    def _kontrole(self, kond):
        bl = [k for k in M.model(kond).kontrole() if not k[3]]
        return [b for b in bl if not (b[0] == "MOC" and b[1].split(":")[0] in OCZEKUJE)]

    def test_parter(self):
        self.assertEqual(self._kontrole(0), [])

    def test_poddasze(self):
        self.assertEqual(self._kontrole(1), [])

    def test_kazdy_pokoj_ma_petle(self):
        p = {q for k in (0, 1) for s in M.model(k).petle().values() for q in s["pom"]}
        self.assertEqual(p, set(C.NAZWY) - {"1.13", "1.14"})            # bez pętli, decyzje inwestora 25.12.2026

    def test_bez_skrzyzowan_w_rzucie(self):
        """P-03: wszystkie rury od belki do belki, także dojścia do innych pokoi."""
        for k in (0, 1):
            r = list(M.model(k).rury().items())
            self.assertEqual([a for a, g in r if not g.is_simple], [])
            szereg = {frozenset((q, s["d"]["szereg"])) for q, s in M.model(k).petle().items() if "szereg" in s["d"]}      # stykają się w złączu
            self.assertEqual([(a, b) for i, (a, g) in enumerate(r) for b, h in r[i + 1:] if g.distance(h) < 39.5 and frozenset((a, b)) not in szereg], [])
            self.assertEqual(M.model(k).skrzyzowania(), [])

    def test_wykrywa_skrzyzowanie(self):
        x = {"A": LineString([(0, 0), (1000, 0)]), "B": LineString([(500, -300), (500, 300)])}
        with mock.patch.object(M, "rury", lambda: x):
            self.assertTrue(M.skrzyzowania())

    def test_dojscia_poddasza_drzwiami(self):
        """P-249: hol i pokój 2.02 przez D-2.07, reszta przez siłownię i D-2.06; południe siłowni tunelem za ścianką."""
        P = M.model(1)
        o = P.BUD["otwory"]
        for n, k in (("D-2.07", {"01", "02", "03", "06"}), ("D-2.06", {"04", "05", "07", "08", "09", "10"})):
            b = C.box(*o[n]["rect"])
            self.assertEqual({q[-2:] for q, (z, p, *_) in P.dojscia().items() if z.intersects(b) and p.intersects(b)}, k)
        belka = C.box(*next(v[:4] for v in P.D["przejscia"] if "Poz-0.1" in v[4]))
        for q, (z, p, *_) in P.dojscia().items():
            self.assertFalse(z.intersects(belka) or p.intersects(belka), q)
        self.assertEqual(P.obwody(), 13)

    def test_garaz_rzadziej(self):
        self.assertTrue(all(s["Tb"] == 300 for s in M.petle().values() if "1.15" in s["pom"]))

    def test_co01_pod_oknem_o11(self):
        """P-193: pięć par z garażu przechodzi przez światło O11, a dalej przez otwór D4; żadna przez mur nośny."""
        o = C.otwory(0)
        for n in ("O11", "D4"):
            b = C.box(*o[n]["rect"])
            k = [q for q, (z, p, *_) in M.dojscia().items() if z.intersects(b) and p.intersects(b)]
            self.assertEqual(sorted(k), ["CO01.01", "CO01.02", "CO01.03", "CO01.07", "CO01.08"])

    def test_pion_s1(self):
        """P-192: pion w 1.14 i we wnęce SP12a holu, poza belkami, trzpieniami i spiżarnią."""
        b = M.BUD
        s = b["instalacje"]["piony"]["S1"]
        otwor = C.box(*s["obudowa"])
        self.assertTrue(M.pomieszczenia()["1.14"].buffer(5).covers(otwor))
        self.assertTrue(C.box(2785, -8885, 3713, -8574).buffer(1).covers(otwor))
        self.assertTrue(all(otwor.buffer(-1).covers(C.Point(x, y).buffer(d / 2 - 2)) for x, y, _, _, d in s["rury"]))
        for i, (x, y, *_, d) in enumerate(s["rury"]):
            for u, v, *_, e in s["rury"][i + 1:]:
                self.assertGreaterEqual(C.math.dist((x, y), (u, v)), (d + e) / 2)
        for v in [q["rect"] for q in b["belki"].values()] + [q for k in b["trzpienie"].values() for r in k.values() for q in (r if isinstance(r[0], list) else [r])]:
            self.assertFalse(otwor.intersects(C.box(*v)), v)
        self.assertEqual(S1.kontrola(), [])
        for k, g in C.kanaly().items():
            self.assertGreaterEqual(min(q.distance(otwor) for q in g), 66, k)

    def test_trasy(self):
        self.assertEqual(C.kontrola_tras(), [])

    def test_wykrywa_zalamanie(self):
        self.assertTrue(PO.ostre(LineString([(0, 0), (500, 0), (0, 10)])))
        self.assertFalse(PO.ostre(LineString(PO.luki([(0, 0), (900, 0), (900, 900)])[0])))

    def test_dokumenty(self):
        brak = []
        for pom in C.NAZWY:
            d = next((ROOT / "02_Kondygnacje").glob(f"*/{pom}_*"))
            pl = [p for p in d.rglob("*.pdf") if p.with_suffix(".dwg").exists()]
            for rodzaj, wz in (("funkcja", ("F-", "P4-02")), ("elektryka", ("IE-", "P4-12")), ("sanitarne", ("IS-",)), ("podłogówka", (f"CO-{pom}",))):
                if not any(p.name.startswith(wz) for p in pl):
                    brak.append(f"{pom}: {rodzaj}")
        self.assertEqual(brak, [])


if __name__ == "__main__":
    unittest.main()
