# -*- coding: utf-8 -*-
"""Kable poddasza (P-253): ile ich jest, jakie mają wymiary i czy mieszczą się na trasie. Dane: kable_poddasza.yaml, punkty: pokoj.yaml 2.01–2.07.
kable_poddasza.py wypisuje kontrole."""
import math
import sys
from functools import lru_cache

import technika_t2 as T2

K = T2.czytaj(T2.INST / "kable_poddasza.yaml")
WYP = 0.40                                             # najwyższe wypełnienie koryta i otworu


@lru_cache(None)
def kable():
    """[(id kabla, typ, pokój, punkt, skąd, tor, xyz)] — jeden wpis na żyłowany odcinek od rozdzielni; lampy jednego kabla liczone raz."""
    o, byly = [], set()
    for f in sorted((T2.ROOT / "02_Kondygnacje/02_Poddasze").glob("2.0*/pokoj.yaml")):
        y = T2.czytaj(f)
        for k, v in y["punkty"].items():
            ids, typ = v["kabel"][0], v["kabel"][1]
            if typ in ("—", "Peszel Ø50 z pilotem") or typ.startswith("H07RN"):   # przepust przy TV i klimatyzacja mają własne trasy
                continue
            st = str(v.get("obwod")) + " " + str(v.get("ster"))
            parter = "SATEL" in st or k.startswith("LAN") or k in ("AP03", "CAM10", "PN5", "UP-RP1", "ZRZUT-RP1")
            for i in ids.split():
                if i == "C336":                        # peszel od pieca do sterownika sauny, nie wchodzi do RP1
                    continue
                if i in byly:
                    continue
                byly.add(i)
                t = "U/UTP Cat.6" if i == "C163" else typ
                p = parter or i == "C483"
                o.append((i, t, y["pomieszczenie"], k, "S1" if p else "RP1", "230" if typ.startswith(("YDYp", "5×4")) and "24 V" not in typ else "selv", v["xyz"]))
    return o


def wym(t):
    return K["srednice"][t]


def pole(q):
    return sum(math.prod(wym(c[1])) for c in q)


def przez(co):
    """Kable w przekroju: wejscie, koryto (najgorszy przekrój wg toru), zejscie, numer pokoju."""
    q = kable()
    if co == "wejscie":
        return [c for c in q if c[4] == "S1"]
    if co in ("230", "selv"):                          # do szafy; LAN i SATEL omijają RP1
        return [c for c in q if c[5] == co and c[2] != "2.07" and c[4] == "RP1" or co == "selv" and c[3] in ("UP-RP1", "ZRZUT-RP1")]      # osprzęt strychu: ścianami strychu
    if co == "2.04":
        return [c for c in q if c[2] in ("2.04", "2.05")]
    return [c for c in q if c[2] == co]


def przekroje():
    """{(odcinek, tor): kable} w najbardziej obciążonym przekroju koryt na zachód i na wschód od RP1."""
    q, w = kable(), ("2.03", "2.04", "2.05", "2.06")
    return {(o, t): [c for c in q if c[5] == t and (c[4] == "S1" if o == "zach" else c[2] in w)] for o in ("zach", "wsch") for t in ("230", "selv")}


def beczka(pkt, w, h):
    """Prostopadłościany odcinków wiązki."""
    for a, b in zip(pkt, pkt[1:]):
        dx = w / 2 if abs(b[1] - a[1]) > abs(b[0] - a[0]) else 0
        dy = 0 if dx else w / 2
        yield (min(a[0], b[0]) - dx, min(a[1], b[1]) - dy, min(a[2], b[2]) - h / 2, max(a[0], b[0]) + dx, max(a[1], b[1]) + dy, max(a[2], b[2]) + h / 2)


def odl(a, b):
    return max(max(a[i] - b[i + 3], b[i] - a[i + 3]) for i in range(3))


def belki():
    """Jętki, słupy, ściany nośne i komin jako bryły, h od posadzki."""
    N = T2.T["nad_sufitem"]
    J = N["jetki"]
    b = [(f"jętka {x}", (x - J["b"] / 2, T2.jetka_y0(x), J["h"][0], x + J["b"] / 2, J["y"][1], J["h"][1])) for x in T2.BUD["dach"]["krokwie"]["K-1"]["x"]]
    for k, v in T2.BUD["dach"]["slupki"].items():
        b += [(f"słup {k} {x}", (x - 60, y - 60, 0 if k == "Sd-2" else 2600, x + 60, y + 60, 3400)) for x, y in v]
    for k, s in T2.BUD["sciany"].items():
        if s["kond"] == 1 and s["klasa"] in ("nosna", "zewn"):
            b += [("ściana nośna " + k, (r[0], r[1], 0, r[2], r[3], N["sciany_h"].get(k, 4000))) for r in s["rdzen"]]
    b += [("komin", (r[0] - 50, r[1] - 50, 0, r[2] + 50, r[3] + 50, 4000)) for r in T2.BUD["dach"]["komin"]["rdzen"]]
    kl = N["klapa"]
    return b + [("klapa", (kl[0], kl[1], 2500, kl[2], kl[3], 3200))]


def kontrole():
    """[(co, szczegół, wartość, minimum)]"""
    w = []
    d = lambda a, b, c, m=0: w.append((a, b, round(c, 1), m))
    E, L, Z = K["wejscie"], K["koryto"], K["zejscie_RP1"]
    kan = T2.wszystkie()
    P = [b for b in belki()]

    def kanaly(naz, bryla, min_=5, bez=()):
        z = [(min(T2.do_bryly(p, bryla) for p in T2.probki(pkt, 20)) - r, k) for k, (pkt, r) in kan.items() if k not in bez]
        d("kable / kanał powietrza", f"{naz} / {min(z)[1]}", min(z)[0], min_)

    def bel(naz, bryla, bez=()):
        z = [(odl(bryla, b), n) for n, b in P if n not in bez]
        d("kable / konstrukcja", f"{naz} / {min(z)[1]}", min(z)[0], 0)
    # otwór w stropie i szczelina
    q = przez("wejscie")
    A = pole(q) + sum(v[1] ** 2 for v in K["wlz"].values())
    o, s, j = E["otwor"], E["szczelina"], E["szczelina_jetki"]
    d("wypełnienie, zapas do 40 %", f"otwór S1, {len(q) + 1} kabli", WYP * 100 - A / ((o[2] - o[0]) * (o[3] - o[1])) * 100)
    d("wypełnienie, zapas do 40 %", "szczelina w jętce i pionie", WYP * 100 - A / min((q_[2] - q_[0]) * (q_[3] - q_[1]) for q_ in (s, j)) * 100)
    kanaly("pion SP12a", (s[0], s[1], 20, j[2], s[3], 2500))
    kanaly("szczelina jętki", (j[0], -9550, 2505, j[2], j[3], 2685))
    d("szczelina między deskami jętki", "mm", min(j[0] - (E["jetka_x"] - 40), E["jetka_x"] + 40 - j[2]), 0)
    for n, r in T2.BUD["instalacje"]["piony"]["S1"].items():
        if n == "rury":
            d("otwór kabli / rury pionu S1", "mm", min(o[0] - x - dd / 2 for x, y, _, _, dd in r), 10)
    for g, naz, rodz, l in podloga():
        d("otwór kabli / rury w podłodze", naz, l.distance(T2.box(*o)) - rodz / 2, 0)
    # koryta
    H = L["h"][1] - L["h"][0]
    for o_, v in L["odcinki"].items():
        k0 = (v["x"][0], v["230"][0], L["h"][0], v["x"][1], v["selv"][1], L["h"][1])
        kanaly("koryto " + o_, k0)
        bel("koryto " + o_, k0)
        d("koryto pod skosem", o_, (min(T2.lico(x, y) for x in range(v["x"][0], v["x"][1], 100) for y in (k0[1], k0[4])) - L["h"][1]) * .866, 20)
        for tor in ("230", "selv"):
            q = przekroje()[o_, tor]
            A = pole(q) + (400 if tor == "230" and o_ == "zach" else 0)
            d("wypełnienie, zapas do 50 %", f"koryto {tor} {o_}, {len(q)} kabli", 50 - A / ((v[tor][1] - v[tor][0]) * H) * 100)
    # odejścia
    for k, v in K["galezie"].items():
        A = pole(przez(k)) + (pole(przez("2.05")) if k == "2.04" else 0) * 0
        d("wypełnienie wiązki, zapas do 60 %", f"odejście {k}, {len(przez(k))} kabli", 60 - A / math.prod(v["wym"]) * 100)
        for i, b in enumerate(beczka(v["pkt"], *v["wym"])):
            kanaly(f"odejście {k}.{i + 1}", b)
            bel(f"odejście {k}.{i + 1}", b)
            d("odejście pod skosem", f"{k}.{i + 1}", min((T2.lico(x, y) - b[5]) * .866 for x in (b[0], b[3]) for y in (b[1], b[4])), 5)
    # zejście do szafy: jedna warstwa w pustce rusztu
    R = T2.T["RP1"]["box"]
    for tor in ("230", "selv"):
        a, b = Z[tor]
        q = przez(tor)
        d("zejście do RP1: zapas szerokości", f"{tor}: {len(q)} kabli, {Z['warstwy'][tor]} warstwy, pas {b - a}", b - a - sum(wym(c[1])[0] + 1.5 for c in q) / Z["warstwy"][tor] - (22 if tor == "230" else 0), 0)
        d("zejście w obrysie szafy", tor, min(a - R[0], R[3] - b), 0)
        d("kabel w pustce rusztu", tor, Z["pustka"] - max(20 if tor == "230" else 0, sum(sorted((wym(c[1])[1] for c in q))[-Z["warstwy"][tor]:])), 0)
        for x in T2.BUD["dach"]["krokwie"]["K-1"]["x"]:
            d("zejście obok jętki", f"{tor} / {x}", max(a - x - 90, x - 90 - b), 0) if abs(x - (a + b) / 2) < 900 else None
    d("szczelina nad SP08 poza otworem drzwi", "mm", Z["szczelina_SP08"][0] - T2.BUD["otwory"]["D-2.07"]["rect"][2], 100)
    # spadki napięcia 24 V (D2) i 230 V
    for i, t, pok, pk, sk, tor, xyz in kable():
        l = dlugosc(pok, xyz, sk)
        if "24 V DC" in t:
            W = moc24(pok, pk)
            du = 2 * l * W / 24 * .0175 / 2.5 / 24 * 100
            d("LED 24 V: zapas do ΔU 3 %", f"{pk}, {W:.0f} W, {l:.0f} m", 3 - du)
        if t == "U/UTP Cat.6":
            d("skrętka ≤ 90 m", pk, 90 - l - 15)
    return w


@lru_cache(None)
def podloga():
    import warstwa_podlogi as W
    return [(g, n, W.WYM[r][0], l) for g, n, r, l in W.przewody() if g in ("magistrala CO", "woda", "odpływ")]


@lru_cache(None)
def moce():
    return {(y["pomieszczenie"], k): v for y in (T2.czytaj(f) for f in (T2.ROOT / "02_Kondygnacje/02_Poddasze").glob("2.0*/pokoj.yaml")) for k, v in y["punkty"].items()}


def moc24(pok, pk):
    s = pk[:-1] if pk[-1].isalpha() else None                  # mostki Si2a–c zasila jeden kabel
    q = [v for (p, k), v in moce().items() if p == pok and (k == pk or s and k.startswith(s) and "mostek" in v["kabel"][1])]
    return sum(float(v["oprawa"][1]) for v in q if v.get("oprawa")) or 40      # założenie, gdy karta oprawy nie podaje mocy


def dlugosc(pok, xyz, skad="RP1"):
    """Długość po trasie, m, z 1,5 m zapasu w szafie."""
    x0, a = (6600, 3.2) if skad == "RP1" else (3180, 6.0)          # zejście do RP1; pion z kotłowni do RACK
    x, y, h = xyz
    g = K["galezie"].get(pok)
    if not g:
        return (abs(x - x0) + abs(y + 9440) + 2650 - h) / 1000 + a
    p = g["pkt"]
    if pok == "2.05":
        p = [[12740, -9440, 2650], *p]
    l = abs(p[0][0] - x0) + sum(math.dist(u, v) for u, v in zip(p[:-1], p[1:-1]))
    u, v = p[-2], p[-1]
    yy = max(min(y, max(u[1], v[1])), min(u[1], v[1]))
    return (l + abs(yy - u[1]) + abs(y - yy) + abs(x - u[0]) + max(0, 2650 - h)) / 1000 + a


if __name__ == "__main__":
    w = kontrole()
    zle = [q for q in w if q[2] < q[3]]
    print(len(kable()), "kabli,", len(w), "kontroli, błędy:", len(zle))
    for q in zle:
        print("BŁĄD", *q)
    if "-v" in sys.argv:
        for q in w:
            print(*q, sep=" | ")
    sys.exit(bool(zle))
