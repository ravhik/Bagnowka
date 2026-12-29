"""Przydział kanałów sterowania w szafach (P-181): wejścia, wyjścia i ściemniacze ze wszystkich punktów domu.

Wejście może mieć tylko jeden punkt. Wyjście mogą dzielić punkty jednego pomieszczenia i jednej grupy (np. oprawy Ł1a, Ł1b, Ł1c).
Użycie: adresy.py wypisuje zajętość modułów i powtórzone kanały.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PUNKTY = ROOT / "01_Baza_Domu/instalacje/punkty_parter_baza.json"
WZOR = re.compile(r"(?:(RPral|R-AUT|RG|RP1)/)?(IO\d|PWM\d|DIM\d)\.(DI|DO|IN|CH|O)(\d+)(?:\s*[-–]\s*(\d+))?((?:\s*[,/]\s*(?:DI|DO|IN|CH|O)\d+)*)")


def kanaly(tekst, szafa):
    """{(szafa, moduł, rodzaj, numer)} z opisu kanału, np. „IO2.DI01-04”, „IO3.DO01 ZAŁ / DO02 KIER”."""
    out = set()
    for s, m, r, a, b, reszta in WZOR.findall(str(tekst)):
        s = s or szafa
        out |= {(s, m, r, n) for n in range(int(a), int(b or a) + 1)}
        out |= {(s, m, x, int(n)) for x, n in re.findall(r"(DI|DO|IN|CH|O)(\d+)", reszta)}
    for m, reszta in re.findall(r"(IO\d)\.D[IO]\d+[^;/]*((?:/\s*D[IO]\d+[^;/]*)+)", str(tekst)):
        out |= {(szafa, m, x, int(n)) for x, n in re.findall(r"(DI|DO)(\d+)", reszta)}
    return out


def przydzial(punkty=None):
    """{kanał: [(punkt, pokój, szafa)]}"""
    P = punkty or json.loads(PUNKTY.read_text("utf8"))["punkty"]
    out = defaultdict(list)
    for k, v in P.items():
        for c in kanaly(v[5], v[9]):
            out[c].append((k, v[0]))
    return out


def wspolne_linie():
    """{wejście: punkty}: klawisze tej samej funkcji połączone równolegle na zaciskach, wprost z sterowanie_dzienna.yaml (P-331)."""
    import yaml
    S = yaml.safe_load((ROOT / "01_Baza_Domu/instalacje/sterowanie_dzienna.yaml").read_text("utf8"))
    out = {}
    for l, q in S["linie"].items():
        pkt = {n for n, pt in S["punkty"].items() for m in pt["moduly"] if l in m.get("klawisze", {}).values()}
        for c in kanaly(" ".join(q["we"]), "R-AUT"):
            out[c] = pkt
    return out


def powtorzone(punkty=None):
    """Kanały użyte przez różne funkcje: [(kanał, punkty)]. Styki celowo połączone mają w opisie „równolegle”, styk stanu urządzenia „stan →” lub „styk pomocniczy”."""
    P = punkty or json.loads(PUNKTY.read_text("utf8"))["punkty"]
    zle, wsp = [], wspolne_linie()
    for c, u in sorted(przydzial(punkty).items(), key=str):
        if len(u) < 2 or {k for k, _ in u} <= wsp.get(c, set()):
            continue
        if any(w in P[k][5] for k, _ in u for w in ("równoleg", "styk pomocniczy")):
            continue
        if c[2] in ("DI", "IN") or len({p for _, p in u}) > 1:
            zle.append((c, u))
    return zle


def zajetosc(punkty=None):
    """{(szafa, moduł, rodzaj): liczba zajętych kanałów}"""
    out = defaultdict(int)
    for s, m, r, _ in przydzial(punkty):
        out[s, m, r] += 1
    return dict(out)


if __name__ == "__main__":
    for k, n in sorted(zajetosc().items(), key=str):
        print(*k, n)
    for c, u in powtorzone():
        print("POWTÓRZONY", *c, u)
