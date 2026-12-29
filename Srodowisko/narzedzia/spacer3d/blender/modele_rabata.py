# -*- coding: utf-8 -*-
"""Rośliny ogrodu: geometria wszystkich gatunków z narzedzia/ogrod/e6_flora.py (pokrój, liść, kwiat i wymiary wg e6_ros.GROWTH, drzewa i krzewy w kilku latach) w trzech poziomach szczegółu.
Liść składany z 8 trójkątów wzdłuż nerwu, normalne wygładzone do bryły rośliny, cień wnętrza w kolorze wierzchołków. Ściółka: kora z mikrorzeźbą."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ogrod"))
import e6_flora as F  # noqa: E402
import e6_ros as RO  # noqa: E402

G0 = F.Geo
stan = dict(cz=1.0, sz=1.0, lod=0)


def wyb(n, minimum=3):
    k = min(n, max(minimum, int(round(n * stan["cz"]))))
    return np.sort(np.random.default_rng(n * 7 + 1).permutation(n)[:k])


ix = lambda a, i, n: a[i] if isinstance(a, np.ndarray) and a.ndim and len(a) == n else a


class Geo(G0):
    def add(self, V, F_, C, mat):
        """Igły (osobne czworokąty w dużej liczbie): przerzedzenie z poszerzeniem w poprzek igły."""
        V = np.asarray(V, float)
        if V.ndim == 3 and V.shape[1] == 4 and len(V) > 15000:
            i = wyb(len(V))
            V, C = V[i], np.asarray(C).reshape(-1, 4, 3)[i].reshape(-1, 3)
            a, b = (V[:, 0] + V[:, 1]) / 2, (V[:, 2] + V[:, 3]) / 2
            V = np.stack([a + (V[:, 0] - a) * stan["sz"], a + (V[:, 1] - a) * stan["sz"], b + (V[:, 2] - b) * stan["sz"], b + (V[:, 3] - b) * stan["sz"]], 1)
            F_ = np.arange(4 * len(V)).reshape(-1, 4)
        G0.add(self, V, F_, C, mat)

    def leaves(self, P, D, N, L, W, col, mat=0, droop=.15):
        n = len(P)
        if not n:
            return
        i = wyb(n)
        P, D, N, L, W = P[i], ix(D, i, n), ix(N, i, n), ix(np.asarray(L), i, n), ix(np.asarray(W), i, n) * stan["sz"]
        if stan.get("g") == "D3" and not stan["lod"]:
            L, W = L * .8, W * .85
        L, W = L * (1 + (stan["sz"] - 1) * .35), W
        if not stan["lod"] and n > 9000:                                          # drzewa z bliska: liść sześciokątny, złożony wzdłuż nerwu
            n, c = len(P), ix(np.asarray(col), i, n)
            D = F.nrm(D)
            S = F.nrm(np.cross(D, N))
            U = np.cross(S, D)
            L, W = np.broadcast_to(L, (n,))[:, None], np.broadcast_to(W, (n,))[:, None]
            pk = lambda t, s, w: P + D * L * t + S * W * s * w + U * abs(s) * W * .2 - F.UP * L * droop * t * t
            V = np.stack([pk(0, 0, 0), pk(.3, .5, 1), pk(.68, .5, .78), pk(1, 0, 0), pk(.68, -.5, .78), pk(.3, -.5, 1)], 1)
            c = np.repeat(np.broadcast_to(c, (n, 3))[:, None], 6, 1) * np.array([.86, 1.04, 1.06, 1.1, .98, .96])[None, :, None]
            return self.add(V, (np.arange(n)[:, None, None] * 6 + np.array([[0, 1, 2, 3], [0, 3, 4, 5]])[None]).reshape(-1, 4), c.reshape(-1, 3), mat)
        if stan["lod"] or n > 9000:
            return G0.leaves(self, P, D, N, L, W, ix(col, i, n), mat, droop)
        n, col = len(P), ix(col, i, n)
        D = F.nrm(D)
        S = F.nrm(np.cross(D, N))
        U = np.cross(S, D)
        L, W = np.broadcast_to(L, (n,))[:, None], np.broadcast_to(W, (n,))[:, None]
        pk = lambda t, s, w: P + D * L * t + S * W * s * w + U * abs(s) * W * .22 - F.UP * L * droop * t * t
        V = np.stack([pk(0, 0, 0), pk(.32, -.5, .92), pk(.30, 0, 0), pk(.32, .5, .92), pk(.68, -.5, .80), pk(.66, 0, 0), pk(.68, .5, .80), pk(1, 0, 0)], 1)
        f = np.array([[0, 3, 2, 1], [1, 2, 5, 4], [2, 3, 6, 5], [4, 5, 6, 7]])
        c = np.repeat(np.asarray(col)[:, None], 8, 1) * np.array([.82, 1.04, .88, 1.04, 1.06, .92, 1.06, 1.1])[None, :, None]
        self.add(V, (np.arange(n)[:, None, None] * 8 + f[None]).reshape(-1, 4), c.reshape(-1, 3), mat)

    def blades(self, B, az, L, w, t0, bend, c0, c1, seg=4, mat=0):
        n = len(B)
        if not n:
            return
        q = G0()
        p = G0.blades(q, B, az, L, w, t0, bend, c0, c1, seg, mat)
        i = wyb(n)
        A = [np.asarray(a) if not isinstance(a, np.ndarray) else a for a in (B, az, L, w, t0, bend, c0, c1)]
        A = [ix(a, i, n) for a in A]
        A[3] = A[3] * stan["sz"] * (1.9 if A[3].ndim == 0 and A[3] < .002 else 1)     # łodygi wiech śmiałka: poniżej piksela znikały
        G0.blades(self, *A, seg=seg if stan["lod"] == 0 else 3 if stan["lod"] == 1 else 2, mat=mat)
        return p

    def florets(self, P, N, s, col, mat=2):
        n = len(P)
        if n:
            i = wyb(n)
            if np.ndim(s) == 0 and s == .0042:                                # wiechy śmiałka: mniej i ciemniej niż w renderze
                i, col = i[::2], np.asarray(col) * .72
            if n in (230, 260):                                              # kwiatostan hortensji: ciemniejsze płatki w środku, żeby nie było widać dziur
                q, k = P.mean(0), i[::3]
                G0.florets(self, q + (P[k] - q) * .78, ix(N, k, n), .028 * stan["sz"] ** .5, ix(col, k, n) * [.72, .76, .66], mat)
            G0.florets(self, P[i], ix(N, i, n), ix(np.asarray(s), i, n) * stan["sz"] ** .9, ix(col, i, n), mat)

    def tubes(self, A, B, ra, rb, col, k=5, mat=1):
        n = len(A)
        if n:
            i = wyb(n) if n > 60 else np.arange(n)
            if isinstance(ra, np.ndarray) and len(ra) == n:                  # pień i konary zawsze w całości, przerzedzane tylko gałązki
                i = np.union1d(i, np.flatnonzero(ra > (.011 if stan["lod"] == 0 else .018)))
            z = 1 if stan["lod"] == 0 else 1.4
            A, B = np.asarray(A, float), np.asarray(B, float)
            if isinstance(ra, np.ndarray) and len(ra) == n:                  # odcinki pnia zachodzą na siebie: bez szczelin na załamaniach
                d = F.nrm(B - A) * np.where(ra > .011, ra * .35, 0)[:, None]
                A, B = A - d, B + d
            G0.tubes(self, A[i], B[i], ix(np.asarray(ra), i, n) * z, ix(np.asarray(rb), i, n) * z, ix(np.asarray(col), i, n), k if stan["lod"] == 0 else 3, mat)


F.Geo = Geo
krzew = lambda rgb, lisc, n, **k: lambda nz, m, sd, h, w, se: F.shrub(nz, m, sd, h, w, se, rgb, lisc, int(n * w * (1 if "z0" in k else h)), **k)
# gatunek: (generator z zatwierdzonych wizualizacji E6, liczba wariantów, lata z osobnym modelem, udział elementów w trzech poziomach)
GAT = {
    "D1": (F.birch, 2, (.5, 10, 20), (.55, .3, .08)), "D3": (F.hornbeam, 2, (.5, 10, 20), (.32, .14, .035)), "D4": (F.obelisk, 1, (.5, 10), (.7, .2, .05)),
    "K3": (F.pine, 2, (10,), (.5, .19, .055)), "K4": (F.pine, 3, (10,), (.5, .19, .055)),
    "KR1": (lambda *a: F.hydrangea(*a, "lime"), 2, (.8, 10), (1, .23, .066)), "KR2": (lambda *a: F.hydrangea(*a, "ball"), 3, (.8, 10), (1, .25, .07)),
    "KR3": (krzew((92, 124, 72), .038, 5200), 1, (10,), (.5, .2, .07)), "KR4": (krzew((92, 124, 72), .038, 4200, z0=.9), 1, (10,), (.8, .24, .07)),
    "O1": (lambda nz, m, sd, h, w, se: F.shrub(nz, m, sd, h, w, se, (96, 130, 78), .05, int(2600 * w * h), fruit=(70, 84, 140), nf=int(150 * w)), 2, (.5, 10), (.9, .26, .07)),
    "O3": (F.strawberry, 2, (10,), (1, .5, .16)), "H1": (F.mixed_herbs, 4, (10,), (.8, .3, .09)),
    "T2": (F.miscanthus, 3, (.8, 10), (1, .38, .11)), "T5": (F.deschampsia, 3, (10,), (.7, .22, .07)), "T6": (F.sesleria, 4, (10,), (1, .38, .11)), "T7": (F.feather, 3, (10,), (.7, .24, .07)),
    "B1": (F.nepeta, 2, (10,), (.8, .26, .08)), "B2": (F.salvia, 4, (10,), (1, .38, .11)), "L1": (F.lavender, 3, (10,), (.8, .26, .08)),
    # poza planem nasadzeń: odcinek 0,5 m i koniec żywopłotu, młody świerk, warzywa w skrzyniach i szklarni, pas drzew na horyzoncie
    "ZS": (lambda nz, m, sd, h, w, se: F.hedge_seg(nz, m, sd, h, w, .515, se), 3, (10,), (.55, .2, .07)), "ZK": (F.hedge_end, 1, (10,), (.55, .2, .07)), "ZM": (F.young_spruce, 2, (.5,), (.35, .11, .035)),
    **{f"W{k}": ((lambda k: lambda nz, m, sd, h, w, se: F.veg_plant(nz, m, sd, k))(k), 2, (10,), (1, .45, .16)) for k in range(4)},
    "FL": (lambda *a: F.far_tree(*a), 4, (10,), (None, None, .13)), "FI": (lambda *a: F.far_tree(*a, conifer=True), 2, (10,), (None, None, .13)), "FK": (krzew((66, 88, 46), .34, 1500 / 36), 3, (10,), (None, None, .4)),
}
WYM = {"ZS": (2.1, .85), "ZK": (2.1, .85), "ZM": (1.1, .45), "W0": (.16, .3), "W1": (.34, .3), "W2": (1.3, .4), "W3": (.26, .45), "FL": (11, 8), "FI": (13, 6), "FK": (4.5, 8)}
SZER = (1.0, 1.6, 2.9)                                                     # poszerzenie pozostałych liści w poziomach 0, 1, 2


def wykoncz(me, h, w):
    """Normalne: połowa z liścia, połowa z bryły; ciemniejsze wnętrze i spód."""
    n = len(me.vertices)
    co = np.empty(n * 3, "f4")
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    b = co - [0, 0, h * .35]
    b = b / np.array([w / 2, w / 2, h * .65])
    d = np.linalg.norm(b, axis=1)
    kul = b / np.maximum(d, 1e-6)[:, None]
    a = me.color_attributes["Col"]
    c = np.empty(n * 4, "f4")
    a.data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    ao = np.clip(.42 + .62 * d ** 1.3, .42, 1) * np.clip(.62 + .5 * co[:, 2] / h, .62, 1.05)
    c[:, :3] *= ao[:, None]
    a.data.foreach_set("color", np.clip(c, 0, 1).ravel())
    pn = np.empty(len(me.polygons) * 3, "f4")
    me.polygons.foreach_get("normal", pn)
    pn = np.repeat(pn.reshape(-1, 3), 4, 0)
    vi = np.empty(len(me.loops), "i4")
    me.loops.foreach_get("vertex_index", vi)
    k = kul[vi] + [0, 0, .45]
    k /= np.linalg.norm(k, axis=1, keepdims=True)
    s = np.sign((pn * k).sum(1))[:, None]
    q = pn * np.where(s == 0, 1, s) * .55 + k * .75
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    me.shade_smooth()
    me.normals_split_custom_set(q.tolist())


def korona(me, h, w, g):
    """Drzewa i żywopłot: normalne liści skierowane na zewnątrz korony, wnętrze i dół ciemniejsze; kora brzozy biała z ciemnymi smugami."""
    n = len(me.vertices)
    co = np.empty(n * 3, "f4")
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mi = np.empty(len(me.polygons), "i4")
    me.polygons.foreach_get("material_index", mi)
    pv = np.empty(len(me.loops), "i4")
    me.loops.foreach_get("vertex_index", pv)
    drewno = np.zeros(n, bool)
    drewno[pv.reshape(-1, 4)[mi == 1].ravel()] = g[0] in "DF"
    a = me.color_attributes["Col"]
    c = np.empty(n * 4, "f4")
    a.data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    if g in ("ZS", "ZK"):
        d = np.clip(np.maximum(np.abs(co[:, 1]) / (w / 2 - .1 * co[:, 2] / h), co[:, 2] / h), 0, 1.05)
        ao = (np.clip((d - .78) / .22, 0, 1) ** 1.3 * 1.5 + .35) * (.86 + .28 * np.sin(co[:, 0] * 9 + co[:, 2] * 6 + np.sin(co[:, 2] * 11)) ** 2)
        kul = co * [0, 1.6, 0] + np.outer(np.clip((co[:, 2] - h * .82) / (h * .18), 0, 1), [0, 0, 1.6]) + [0, 0, .25]
        if g == "ZK":
            kul[:, 0] += .8
    else:
        z = co[:, 2] / h
        r = np.hypot(co[:, 0], co[:, 1])
        k = np.clip((z * 14).astype(int), 0, 14)
        R = np.array([np.percentile(r[(k == q) & ~drewno], 94) if ((k == q) & ~drewno).sum() > 20 else w / 2 for q in range(15)])[k]
        d = np.clip(r / np.maximum(R, .05), 0, 1.1)
        ao = np.clip(.42 + .55 * d ** 1.5, 0, 1) * np.clip(.72 + .4 * z, .72, 1.08)
        kul = np.column_stack([co[:, :2] / np.maximum(R, .05)[:, None], (z - .45) * 1.1 + .25])
    if g[0] == "D":                                                          # kora
        baz = {"D1": (.74, .72, .68), "D3": (.22, .20, .17), "D4": (.24, .21, .19)}[g]
        sm = np.sin(co[:, 2] * 23 + np.sin(co[:, 0] * 40) * 2) * np.sin(co[:, 2] * 61 + 1.3)
        c[drewno, :3] = np.array(baz) * np.where((sm[drewno] > .55) & (g == "D1"), .22, np.clip(.86 + .14 * sm[drewno], .6, 1))[:, None]
        ao = np.where(drewno, np.clip(.75 + .25 * (1 - z), .6, 1), ao)
    c[:, :3] *= ao[:, None]
    if g in ("ZS", "ZK"):                                                     # rdzeń (ostatnia skrzynka) w barwie cienia, a nie czarny
        c[:, :3] *= [1.5, 1.35, 1.15]
        c[-8:, :3] = F.srgb((40, 58, 30))
    a.data.foreach_set("color", np.clip(c, 0, 1).ravel())
    pn = np.empty(len(me.polygons) * 3, "f4")
    me.polygons.foreach_get("normal", pn)
    pn = np.repeat(pn.reshape(-1, 3), 4, 0)
    k = kul[pv]
    k = k / np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-6)
    s = np.sign((pn * k).sum(1))[:, None]
    q = pn * np.where(s == 0, 1, s) * .5 + k * .8
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    gl = np.empty(n * 3, "f4")
    me.shade_smooth()
    me.vertices.foreach_get("normal", gl)
    dl = drewno[pv]
    q[dl] = gl.reshape(-1, 3)[pv][dl]
    me.normals_split_custom_set(q.tolist())


def rosliny(M):
    m = [mat("Liść", kol_wierz=True, szorst=.52, dwu=True), mat("Pęd", kol_wierz=True, szorst=.8), mat("Kwiat", kol_wierz=True, szorst=.7, dwu=True)]
    m.append(m[1])
    for q in m:
        q["lisc"] = 1
    for g, (f, war, lata, czesc) in GAT.items():
        for et in lata:
            h, w = WYM.get(g) or RO.size(g, et)
            for v in range(1 if et < 1 and g[0] in "DKO" else war):                    # młode okazy różnią się tylko obrotem i skalą
                for l, cz in enumerate(czesc):
                    if cz is None:
                        continue
                    stan.update(g=g, cz=cz, sz=SZER[l] * (1.35 if g[0] == "K" and g[1] in "34" else 1) * (1.25 if g[0] == "D" and l else 2.1 if g[0] == "Z" and g != "ZM" else 1) * (1.6 if g[0] == "F" else 1), lod=l)
                    n = f"{g}_{v}_E{et:g}_L{l}"
                    me = f(n, m, 100 + v * 17 + sum(map(ord, g)), h, w, "lato")
                    if g not in ("ZS", "ZK", "D1", "D3", "D4", "FL", "FI", "FK"):
                        wykoncz(me, h, w)
                    else:
                        korona(me, h, w, g)
                    o = bpy.data.objects.new(n, me)
                    bpy.context.collection.objects.link(o)
                    o["gat"], o["war"], o["lod"], o["et"], o["lm"] = g, v, l, et, 0
                    me.uv_layers.new(name="UV0")
                    if v == 0:
                        print("  ", n, len(me.polygons) * 2, flush=True)


def sciolka(M):
    """Rabaty: kora na siatce 12 cm z mikrorzeźbą ±15 mm, przy krawędzi poziom z projektu."""
    J = json.loads((BUD / "ogrod.json").read_text("utf8"))
    V, FF = np.fromfile(BUD / "ogrod.v.bin", "f4").reshape(-1, 3), np.fromfile(BUD / "ogrod.f.bin", "u4").reshape(-1, 3)
    for e in J["el"]:
        if e["m"] != "kora":
            continue
        v, f = V[e["v"][0]:sum(e["v"])], FF[e["f"][0]:sum(e["f"])]
        o = obj(e["n"], v * 1000, f, M["kora"])
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
        bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges)
        x0, y0, x1, y1 = v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max()
        sk = .16
        for a, b, n in ((x0, x1, (1, 0, 0)), (y0, y1, (0, 1, 0))):
            for t in np.arange(a + sk, b, sk):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(t if n[0] else 0, t if n[1] else 0, 0), plane_no=n)
        br = [q for q in bm.verts if q.is_boundary]
        for q in bm.verts:
            if not q.is_boundary:
                q.co.z += .014 * noise.noise(q.co * 3.1) + .011 * noise.noise(q.co * 9.7) + .012
        for q in bm.faces:
            if q.normal.z < 0:
                q.normal_flip()
        bm.to_mesh(o.data)
        bm.free()
        o.data.shade_smooth()
        o["info"], o["w"], o["k"], o["lm"] = e["n"], "ogrod", 9, 0


if __name__ == "__main__":
    for n, f in (("rosliny", rosliny), ("sciolka", sciolka)):
        if not ARG or n in ARG:
            M = nowa()
            f(M)
            zapisz(n, "rabata", (f.__doc__ or __doc__).strip(), lm=False)
