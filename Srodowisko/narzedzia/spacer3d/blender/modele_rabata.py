# -*- coding: utf-8 -*-
"""Rośliny rabaty południowej: geometria gatunków z narzedzia/ogrod/e6_flora.py (pokrój, liść, kwiat i wymiary w 10. roku wg e6_ros.GROWTH) w trzech poziomach szczegółu.
Liść składany z 8 trójkątów wzdłuż nerwu, normalne wygładzone do bryły rośliny, cień wnętrza w kolorze wierzchołków. Ściółka: kora z mikrorzeźbą."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ogrod"))
import e6_flora as F  # noqa: E402
import e6_ros as RO  # noqa: E402

LOD = {0: (1.0, 1.0), 1: (.38, 1.6), 2: (.11, 2.9)}                      # poziom: (część elementów, poszerzenie)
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
        L, W = L * (1 + (stan["sz"] - 1) * .35), W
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
        A[3] = A[3] * stan["sz"]
        G0.blades(self, *A, seg=seg if stan["lod"] == 0 else 3 if stan["lod"] == 1 else 2, mat=mat)
        return p

    def florets(self, P, N, s, col, mat=2):
        n = len(P)
        if n:
            i = wyb(n)
            G0.florets(self, P[i], ix(N, i, n), ix(np.asarray(s), i, n) * stan["sz"] ** .9, ix(col, i, n), mat)

    def tubes(self, A, B, ra, rb, col, k=5, mat=1):
        n = len(A)
        if n:
            i = wyb(n) if n > 60 else np.arange(n)
            z = 1 if stan["lod"] == 0 else 1.4
            G0.tubes(self, np.asarray(A)[i], np.asarray(B)[i], ix(np.asarray(ra), i, n) * z, ix(np.asarray(rb), i, n) * z, ix(np.asarray(col), i, n), k if stan["lod"] == 0 else 3, mat)


F.Geo = Geo
GAT = {"B2": (F.salvia, 4), "T6": (F.sesleria, 4), "T2": (F.miscanthus, 3), "KR1": (lambda *a: F.hydrangea(*a, "lime"), 3), "K4": (F.pine, 3)}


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


def rosliny(M):
    m = [mat("Liść", kol_wierz=True, szorst=.52, dwu=True), mat("Pęd", kol_wierz=True, szorst=.8), mat("Kwiat", kol_wierz=True, szorst=.7, dwu=True)]
    m.append(m[1])
    for q in m:
        q["lisc"] = 1
    for g, (f, war) in GAT.items():
        h, w = RO.size(g, 10)
        for v in range(war):
            for l, (cz, sz) in LOD.items():
                kor = .5 if g == "K4" else .6 if g == "KR1" and l else 1
                stan.update(cz=cz * kor, sz=sz * (1.35 if g == "K4" else 1), lod=l)
                me = f(f"{g}_{v}_L{l}", m, 100 + v * 17 + sum(map(ord, g)), h, w, "lato")
                wykoncz(me, h, w)
                o = bpy.data.objects.new(f"{g}_{v}_L{l}", me)
                bpy.context.collection.objects.link(o)
                o["gat"], o["war"], o["lod"], o["lm"] = g, v, l, 0
                l0 = me.uv_layers.new(name="UV0")
                if l == 0 or v == 0:
                    print("  ", o.name, len(me.polygons) * 2)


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
