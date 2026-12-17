# -*- coding: utf-8 -*-
"""Niezależna kontrola modelu IFC budynku wobec dokumentacji: geometria czytana z pliku IFC (ifcopenshell.geom, otwory wycięte), nie z danych YAML.
1) przekroje +1,10 nad posadzką parteru i piętra ↔ linie ścian z podkładów K01/K02 (DXF);  2) powierzchnie pomieszczeń ↔ PB;  3) rzędne ↔ PB A04–A08;
4) trzpienie, stopy i ławy ↔ wektory PW K (PDF);  5) otwory ↔ wymiary PB.  Wynik: Kontrola/roznice_bim.csv, .json i PDF z nałożeniem."""
import csv, json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ezdxf, shapely, ifcopenshell, ifcopenshell.geom, numpy as np, pymupdf, trimesh, yaml
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MP
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
from bagnowka import sciezki as S
from bagnowka.budynek import wiel

W = []


def dodaj(grupa, co, zrodlo, wymaganie, ifc, odch, wynik, uwaga=""):
    W.append(dict(grupa=grupa, element=co, dokument=zrodlo, wartosc_dok=wymaganie, wartosc_ifc=ifc, odchylka=odch, wynik=wynik, uwaga=uwaga))


def siatki(f, klasy):
    s = ifcopenshell.geom.settings(); s.set("use-world-coords", True); out = {}
    el = [e for k in klasy for e in f.by_type(k)]
    it = ifcopenshell.geom.iterator(s, f, 4, include=el)
    if it.initialize():
        while True:
            q = it.get(); e = f.by_id(q.id); V = np.array(q.geometry.verts).reshape(-1, 3) * 1000; F = np.array(q.geometry.faces).reshape(-1, 3)
            out[getattr(e, "Tag", None) or e.Name] = (e, trimesh.Trimesh(V, F, process=True));
            if not it.next(): break
    return out


def przekroj(mesh, z):
    """Przekrój poziomy: każda spójna bryła osobno (mur, ocieplenie), suma wyników."""
    if z < mesh.bounds[0][2] or z > mesh.bounds[1][2]: return Polygon()
    return unary_union([_przekroj(c, z) for c in mesh.split(only_watertight=False) if c.bounds[0][2] < z < c.bounds[1][2]])


def _przekroj(mesh, z):
    o = trimesh.intersections.mesh_plane(mesh, (0, 0, 1), (0, 0, z + .013))
    if not len(o): return Polygon()
    L = [LineString(np.round(q[:, :2], 0)) for q in o if np.linalg.norm(np.round(q[0], 0) - np.round(q[1], 0)) > .2]
    g = [p for p in polygonize(shapely.set_precision(unary_union(L), 1.0))]
    return unary_union([p for p in g if mesh_w(mesh, p.representative_point(), z)]) if g else Polygon()


def mesh_w(mesh, p, z):
    """Czy punkt leży w bryle: parzystość przecięć promienia w dół."""
    T = mesh.triangles; a, b, c = T[:, 0, :2], T[:, 1, :2], T[:, 2, :2]; q = np.array([p.x, p.y])
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); ok = np.abs(d) > 60                                                  # bez trójkątów pionowych
    u = np.full(len(T), -1.); v = u.copy()
    u[ok] = ((b[ok, 1] - c[ok, 1]) * (q[0] - c[ok, 0]) + (c[ok, 0] - b[ok, 0]) * (q[1] - c[ok, 1])) / d[ok]
    v[ok] = ((c[ok, 1] - a[ok, 1]) * (q[0] - c[ok, 0]) + (a[ok, 0] - c[ok, 0]) * (q[1] - c[ok, 1])) / d[ok]
    w = 1 - u - v; s = (u >= 0) & (v >= 0) & (w >= 0); zz = u * T[:, 0, 2] + v * T[:, 1, 2] + w * T[:, 2, 2]
    z0 = zz[s & (zz < z)]
    return len(np.unique(np.round(z0, 0))) % 2 == 1


def dxf_sciany(k):
    m = ezdxf.readfile(str(S.PROJEKT / f"Projekt sanitarny/_generator/podklady/{k}.dxf")).modelspace(); out = []
    for e in m:
        if e.dxf.layer != "A_Sciany_PB": continue
        if e.dxftype() == "LINE": out.append(((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)))
        elif e.dxftype() == "LWPOLYLINE":
            p = [(q[0], q[1]) for q in e.get_points()]; p += [p[0]] if e.closed else []
            if len(p) > 9 and box(*LineString(p).bounds).area < 2e5: continue                # kanały komina, słupek balustrady
            out += list(zip(p[:-1], p[1:]))
    return out


# znane, świadome różnice: (kondygnacja, prostokąt, opis)
ZNANE = [(0, (-360, -4100, 160, -2040), "okno O2 ma parapet +1,50 — powyżej płaszczyzny cięcia"), (0, (2100, -11960, 2660, -10060), "okno O1 przesunięte o 10 cm na płn. (E5, R-B03)"), (0, (700, -9950, 1850, -9380), "drzwi Dz2 zamurowane (rev2 U1.3, R-B08)"), (0, (8500, -9700, 9200, -8500), "symbol urwania biegu schodów (linie 2D)"),
         (0, (13000, -12350, 13500, -11750), "kanał komina (symbol 2D)"), (0, (9750, -9250, 10050, -8900), "słupek balustrady"), (1, (13400, -13000, 13700, -8000), "ściana osi 5: 18 cm wg PW K zamiast 12 cm (R-B01)"),
         (1, (7780, -8330, 10060, -6950), "rezerwa sauny — układ funkcjonalny W02, nie PB"), (1, (11100, -8350, 12200, -8150), "obudowa odpływu natrysku W02 — przy migracji 2.03"), (1, (13000, -12400, 13500, -11400), "kanał komina (symbol 2D)"),
         (1, (9750, -9250, 10050, -8900), "słupek balustrady"), (1, (2700, -8950, 3200, -8500), "obudowa pionu: w modelu ścianka GK 1,5 cm"), (1, (2700, -10850, 3200, -10000), "obudowa pionu: w modelu ścianka GK 1,5 cm"),
         (0, (6500, -6560, 8050, -6340), "ścianka 1.12 dostawiona do muru SW02 — wspólne lico tynku"), (0, (7480, -5060, 7640, -4150), "ocieplenie od garażu: tynk na wełnie"),
         (0, (2490, -9480, 2800, -8820), "trzpień T-0.2 wg PW K wystaje 14,8 cm w kuchnię, PB rysuje równą ścianę (R-B09, P-25)"),
         (0, (3440, -8600, 3760, -8280), "trzpień T-0.1b/1 24 × 24 wg PW K wystaje ok. 12 cm ze ścianki 1.13 | 1.14 do pom. technicznego")]


def por_sciany(f, sc, kond, z, dxf, strony):
    g = unary_union([przekroj(m, z) for k, (e, m) in sc.items()]); g = g.buffer(.6, join_style="mitre").buffer(-.6, join_style="mitre")
    B = unary_union([p.boundary for p in wiel(g)])
    wew = unary_union([_przekroj(c, z).boundary for e, m in sc.values() for c in m.split(only_watertight=False) if c.bounds[0][2] < z < c.bounds[1][2]])          # także granice mur | ocieplenie
    pk, ok = [], []
    for a, b in dxf:
        L = math.dist(a, b); n = max(2, int(L / 50))
        for t in np.linspace(.02, .98, n): pk.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    P = [Point(p) for p in pk]; d = np.array([min(wew.distance(p), B.distance(p)) for p in P])
    # linie muru (bez tynku) leżą 15 mm wewnątrz lica — sprawdzane względem lica − 15/20 mm
    zb = np.minimum(d, np.minimum(np.abs(d - 15), np.abs(d - 20)))
    zn = np.full(len(P), -1)
    for i, (kk, r, _) in enumerate(ZNANE):
        if kk == kond: zn[[j for j, p in enumerate(P) if box(*r).contains(p)]] = i
    zle = (zb > 6) & (zn < 0); n = len(P)
    dodaj("rzut", f"Ściany kondygnacji {kond}: linie CAD → model", strony, f"{n} punktów co 5 cm", f"{(zb <= 6).sum() / n * 100:.1f} % w ± 6 mm", f"max {zb[zn < 0].max():.0f} mm poza znanymi różnicami", "OK" if not zle.any() else "UWAGA", "; ".join(sorted({ZNANE[i][2] for i in set(zn[zb > 6]) if i >= 0})))
    return g, np.array(pk), zb, zn, zle


def rys_rzut(ax, g, dxf, pk, zle, tyt):
    for p in wiel(g):
        v, c = [], []
        for r in [p.exterior, *p.interiors]:
            q = list(r.coords); v += q; c += [MP.MOVETO] + [MP.LINETO] * (len(q) - 2) + [MP.CLOSEPOLY]
        ax.add_patch(PathPatch(MP(v, c), fc="#d9c7a3", ec="none"))
    ax.add_collection(LineCollection(dxf, colors="#1b3a6b", linewidths=.45)); q = pk[zle]
    if len(q): ax.plot(q[:, 0], q[:, 1], ".", color="red", ms=3)
    for kk, r, t in ZNANE:
        if (kk == 0) == ("parter" in tyt): ax.add_patch(plt.Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fill=False, ec="#d07000", lw=.8, ls="--"))
    ax.set_xlim(-900, 18700); ax.set_ylim(-18300, 800); ax.set_aspect("equal"); ax.set_title(tyt, fontsize=10, loc="left"); ax.set_xticks([]); ax.set_yticks([])


def wektory_k(str_, gr):
    d = pymupdf.open(str(S.PROJEKT / "PW konstrukcji.pdf"))[str_ - 1]; K = 25.4 / 72 * 100; out = []
    for x in d.get_drawings():
        if abs((x.get("width") or 0) - gr) > .05: continue
        for i in x["items"]:
            if i[0] == "l": out.append(((i[1].x - 220.7) * K, (144.8 - i[1].y) * K, (i[2].x - 220.7) * K, (144.8 - i[2].y) * K))
    return np.array(out)


def main():
    S.katalogi(); plik = S.WYJ["ifc"] / S.IFC["W1"]; f = ifcopenshell.open(str(plik)); B = yaml.safe_load((S.DANE / "budynek.yaml").read_text(encoding="utf-8"))
    M = siatki(f, ["IfcWall", "IfcChimney", "IfcSlab", "IfcColumn", "IfcBeam", "IfcFooting", "IfcWindow", "IfcDoor", "IfcMember"])
    zel = lambda t, a, b: {k: v for k, v in M.items() if v[0].is_a() in ("IfcColumn",) and a < v[1].bounds[0][2] < b}
    sc0 = {k: v for k, v in M.items() if v[0].is_a() in ("IfcWall", "IfcChimney") and v[1].bounds[0][2] > -600 and v[1].bounds[0][2] < 100 and not k.startswith(("OBUD", "SC"))}; sc0.update({k: v for k, v in M.items() if k.startswith("T-0")})
    sc1 = {k: v for k, v in M.items() if v[0].is_a() in ("IfcWall", "IfcChimney") and v[1].bounds[0][2] > 2900 and k not in ("Sc-0.1",)}; sc1.update({k: v for k, v in M.items() if k.startswith("T-1")})
    pdf = PdfPages(str(S.WYJ["qa"] / "Nalozenie_IFC_na_CAD.pdf"))
    for kond, sc, z, k, t in ((0, sc0, 1100, "K01", "parter, cięcie +1,10"), (1, sc1, 3890, "K02", "piętro, cięcie +3,89 (0,66 nad posadzką, poniżej wieńca ścianek kolankowych)")):
        dx = dxf_sciany(k); g, pk, zb, zn, zle = por_sciany(f, sc, kond, z, dx, f"{k}.dxf (W0{kond + 1})")
        fig, ax = plt.subplots(figsize=(16.5, 11.7)); rys_rzut(ax, g, dx, pk, zle, f"Nałożenie: przekrój modelu IFC (wypełnienie) i linie ścian {k}.dxf (granatowe) — {t}. Czerwone: odchyłka > 6 mm (W01 rysuje tynk 2,0 cm, PB 1,5 cm). Pomarańczowe ramki: znane różnice.")
        fig.tight_layout(); pdf.savefig(fig); fig.savefig(S.WYJ["rob"] / f"nalozenie_{kond}.png", dpi=110); plt.close(fig)
        for q in sorted({(round(x, -2), round(y, -2)) for x, y in pk[zle]})[:12]: print("  odchyłka", k, q)
    # 2. powierzchnie
    for s in f.by_type("IfcSpace"):
        q = {p.Name: p for r in s.IsDefinedBy for p in (getattr(r.RelatingPropertyDefinition, "Quantities", None) or getattr(r.RelatingPropertyDefinition, "HasProperties", None) or ())}
        pb, a = q["Pow_PB"].NominalValue.wrappedValue, q["Pow_uzytkowa"].NominalValue.wrappedValue; d = a - pb
        uw = {"1.10": "PB dzieli otwartą przestrzeń inną linią i liczy miejsce pod zabudową kominka; suma 1.09 + 1.10 + 1.11 w wierszu niżej", "1.11": "jw. — granica kuchnia | jadalnia umowna", "2.07": "PB liczy tylko część o wysokości > 1,90", "2.01": "PB odlicza otwór schodów (ok. 4 m²)", **{k: "inna metoda liczenia powierzchni pod skosem — PB nie podaje progów wysokości; model: PN-ISO 9836 (< 1,40 m — 0, 1,40–2,20 m — 50 %); do wyjaśnienia z autorem PB" for k in ("2.04", "2.05", "2.06")}}.get(s.Name, "w świetle tynków 1,5 cm; PB liczy do muru" if d < 0 else "")
        dodaj("powierzchnia", f"{s.Name} {s.LongName}", "PB A01/A02", f"{pb:.2f} m²", f"{a:.2f} m²", f"{d:+.2f} m² ({d / pb * 100:+.1f} %)", "OK" if abs(d) / pb < .035 else "UWAGA", uw)
    su = lambda L: sum(float(w["wartosc_ifc"].split()[0]) for w in W if w["grupa"] == "powierzchnia" and w["element"][:4] in L); sp = lambda L: sum(float(w["wartosc_dok"].split()[0]) for w in W if w["grupa"] == "powierzchnia" and w["element"][:4] in L)
    L3 = ("1.09", "1.10", "1.11"); a, p = su(L3) + 1.57, sp(L3); dodaj("powierzchnia", "Strefa dzienna 1.09 + 1.10 + 1.11 (+ 1,57 m² zabudowy kominka)", "PB A01", f"{p:.2f} m²", f"{a:.2f} m²", f"{a - p:+.2f} m² ({(a - p) / p * 100:+.1f} %)", "OK" if abs(a - p) / p < .035 else "UWAGA")
    # 3. rzędne
    zb_ = lambda k: M[k][1].bounds[:, 2]
    R = [("Spód stropu nad parterem", "STROP-0", 0, 2800, "PW K K-2"), ("Wierzch stropu", "STROP-0", 1, 3000, "PW K K-2"), ("Kalenica główna", "DN", 1, 7180, "PB A04"), ("Kalenica skrzydła", "DW", 1, 6880, "PB A04, A06"), ("Okap (wierzch pokrycia)", "DSW", None, 4280, "PB A04"),
         ("Wierzch komina", "KOMIN-1", 1, 7650, "PB A06, A08"), ("Wierzch attyki garażu", "Sc-0.1", 1, 3530, "PB A05"), ("Spód stóp fundamentowych", "F-120", 0, -1800, "PW K K-1, K-10"), ("Spód podciągu Poz-0.4", "Poz-0.4", 0, 2400, "PW K K-2"), ("Spód podciągu Poz-0.5", "Poz-0.5", 0, 2600, "PW K K-2")]
    for n, k, i, v, zr in R:
        if i is None: val = M[k][1].vertices[:, 2]; val = val[val > 4200].min()
        else: val = zb_(k)[i]
        if n == "Wierzch komina": val -= 60                                              # czapa ponad +7,65
        dodaj("rzędna", n, zr, f"{v / 1000:+.2f}", f"{val / 1000:+.2f}", f"{val - v:+.0f} mm", "OK" if abs(val - v) <= 10 else "UWAGA")
    # 4. trzpienie i stopy
    nt = {"parter": 12, "pietro": 13}
    for kn, st in nt.items():
        h = wektory_k(st, .36); D = [LineString([(a[0], a[1]), (a[2], a[3])]).buffer(22) for a in h if abs(abs(a[2] - a[0]) - abs(a[3] - a[1])) < 15 and 12 < abs(a[2] - a[0]) < 700 and -800 < a[0] < 18600 and -18200 < a[1] < 700]
        G = [g for g in wiel(unary_union(D)) if g.area / box(*g.bounds).area > .55]; T = STRtree(G); zle = []; mx = 0; nn = 0
        for k in B["trzpienie"][kn]:
            m = M[k][1].bounds
            if k in ("T-0.2", "T-0.8"): continue
            c = Point((m[0][0] + m[1][0]) / 2, (m[0][1] + m[1][1]) / 2); g = G[T.nearest(c)]; b = g.bounds; dd = math.dist((c.x, c.y), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)); nn += 1
            if dd > 25: zle.append(f"{k}: {dd:.0f} mm")
            else: mx = max(mx, dd)
        dodaj("konstrukcja", f"Trzpienie — {kn}", f"PW K K-{st - 10} (wektory PDF)", f"{nn} szt.", f"{nn - len(zle)} szt. w ± 25 mm", f"max {mx:.0f} mm", "OK" if not zle else "UWAGA", "; ".join(zle))
    w = wektory_k(11, 1.68); w = [a for a in w if -900 < min(a[0], a[2]) and max(a[0], a[2]) < 18700 and min(a[1], a[3]) > -18300 and max(a[1], a[3]) < 800]
    fu = unary_union([przekroj(v[1], -1600) for k, v in M.items() if v[0].is_a("IfcFooting")]); wn = unary_union([przekroj(v[1], -1600).boundary for k, v in M.items() if v[0].is_a("IfcFooting")])
    pk = [Point(a[0] + (a[2] - a[0]) * t, a[1] + (a[3] - a[1]) * t) for a in w for t in np.linspace(.05, .95, max(2, int(math.dist(a[:2], a[2:]) / 100)))]; d = np.array([wn.distance(p) for p in pk])
    dodaj("konstrukcja", "Ławy i stopy fundamentowe — obrys", "PW K K-1 (wektory PDF)", f"{len(pk)} punktów", f"{(d < 30).mean() * 100:.1f} % w ± 30 mm", f"mediana {np.median(d):.0f} mm, max {d.max():.0f} mm", "OK" if (d < 30).mean() > .95 else "UWAGA")
    # 5. otwory
    OT = {"O1": (170, 137, "PB O1 170 × 140; E5: 170 × 137"), "O2": (202, 80, "PB 80/200"), "O5": (275.5, 230, "PB 230/275"), "O6": (300, 230, "PB 230/300"), "O7": (100, 230, "PB 230/100"), "O3-1.03": (80, 230, "PB 230/80"), "O4-1.04": (110, 230, "PB 230/110"), "O3-1.04": (90, 230, "PB 230/90"), "O3-1.05": (84, 230, "PB 230/80; K01 84"), "O8-1.06": (80, 230, "PB 230/80"), "O4-1.07": (190, 230, "PB 230/190"),
          "DG1": (550, 230, "PB 230/550"), "O8-2.01": (120, 190, "PB 190/120"), "O8-2.02": (120, 190, "PB 190/120"), "O8-2.04": (120, 190, "PB 190/120"), "O8-2.05": (120, 190, "PB 190/120"), "O9": (275.5, 227, "PB A07 trapez"), "O11": (92, 110, "PB 92; E5 92 × 110")}
    for k, (s, h, zr) in OT.items():
        e = next(x for x in f.by_type("IfcWindow") + f.by_type("IfcDoor") if x.Tag == k); a, b = e.OverallWidth / 10, e.OverallHeight / 10
        dodaj("otwór", k, zr, f"{s} × {h} cm", f"{a:.1f} × {b:.1f} cm", f"{a - s:+.1f} / {b - h:+.1f} cm", "OK" if abs(a - s) <= 1 and abs(b - h) <= 1 else "UWAGA")
    # 6. stan otworów: każdy element stolarki wypełnia otwór w ścianie
    bez = [x.Tag for x in f.by_type("IfcWindow") + f.by_type("IfcDoor") if not x.FillsVoids]; dodaj("BIM", "Stolarka osadzona w otworach (IfcRelFillsElement)", "IFC", "wszystkie", f"{len(f.by_type('IfcWindow') + f.by_type('IfcDoor')) - len(bez)} szt.", ", ".join(bez) or "0 braków", "OK" if not bez else "UWAGA")
    bo = [x.Tag for x in f.by_type("IfcWindow") + f.by_type("IfcDoor") if not any(r.is_a("IfcRelDefinesByProperties") and r.RelatingPropertyDefinition.Name == "BAG_Otwieranie" for r in x.IsDefinedBy)]; dodaj("BIM", "Okna i drzwi mają zapisany sposób i stronę otwierania", "IFC", "wszystkie", f"{len(f.by_type('IfcWindow') + f.by_type('IfcDoor')) - len(bo)} szt.", ", ".join(bo) or "0 braków", "OK" if not bo else "UWAGA", "strona zawiasu 8 okien rozwierno-uchylnych nie jest określona w PB" if not bo else "")
    lu = [x for x in f.by_type("IfcElement") if not x.is_a("IfcOpeningElement") and not x.ContainedInStructure and not x.Decomposes]; dodaj("BIM", "Elementy przypisane do kondygnacji lub pomieszczenia", "IFC", "wszystkie", f"{len(f.by_type('IfcElement')) - len(f.by_type('IfcOpeningElement')) - len(lu)} szt.", f"{len(lu)} bez przypisania", "OK" if not lu else "UWAGA")
    pr = len(f.by_type("IfcBuildingElementProxy")); dodaj("BIM", "Brak obiektów zastępczych IfcBuildingElementProxy", "IFC", "0", str(pr), "", "OK" if not pr else "UWAGA")
    pdf.close()
    for r in B["roznice_znane"]: W.append(dict(grupa="różnica w dokumentach", element=f"{r['id']} {r['gdzie']}", dokument=f"{r['a']}  |  {r['b']}", wartosc_dok="", wartosc_ifc=r["model"], odchylka="", wynik="DO WYJAŚNIENIA" if r["kto"] != "—" else "ROZSTRZYGNIĘTE", uwaga=f"{r['skutek']}; kto: {r['kto']}"))
    with open(S.WYJ["qa"] / "roznice_bim.csv", "w", newline="", encoding="utf-8-sig") as q: c = csv.DictWriter(q, list(W[0]), delimiter=";"); c.writeheader(); c.writerows(W)
    (S.WYJ["qa"] / "roznice_bim.json").write_text(json.dumps(W, ensure_ascii=False, indent=1), encoding="utf-8")
    for w in W:
        if w["grupa"] != "różnica w dokumentach": print(f"{w['wynik']:<6} {w['grupa']:<13} {w['element'][:62]:<62} {w['wartosc_dok']:<22} {w['wartosc_ifc']:<26} {w['odchylka']}  {w['uwaga'][:110]}")
    return 0


if __name__ == "__main__": sys.exit(main())
