"""Podłogówka i trasy całego domu oraz komplet dokumentów pokoi. Uruchomienie: python -X utf8 test_podlogowka_dom.py (ok. 30 s)."""
import sys
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Srodowisko/narzedzia/pt2"))
import cad_instalacje_dom as C  # noqa: E402
import petla_obrys as PO  # noqa: E402
import podlogowka_dom as M  # noqa: E402
from shapely.geometry import LineString  # noqa: E402

# Moc 1.05 i 1.08 czeka na decyzję inwestora (brak ogrzewania ściennego) — inne błędy są niedopuszczalne
OCZEKUJE = {"1.05", "1.08"}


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
        self.assertEqual(p, set(C.NAZWY) - {"1.14"})                    # 1.14 bez podłogówki, decyzja inwestora 25.12.2026

    def test_bez_skrzyzowan_w_rzucie(self):
        """P-03: wszystkie rury od belki do belki, także dojścia do innych pokoi."""
        for k in (0, 1):
            r = list(M.model(k).rury().items())
            self.assertEqual([a for a, g in r if not g.is_simple], [])
            self.assertEqual([(a, b) for i, (a, g) in enumerate(r) for b, h in r[i + 1:] if g.distance(h) < 39.5], [])

    def test_wykrywa_skrzyzowanie(self):
        x = {"A": LineString([(0, 0), (1000, 0)]), "B": LineString([(500, -300), (500, 300)])}
        with mock.patch.object(M, "rury", lambda: x):
            self.assertTrue(M.skrzyzowania())

    def test_garaz_rzadziej(self):
        self.assertTrue(all(s["Tb"] == 300 for s in M.petle().values() if "1.15" in s["pom"]))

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
