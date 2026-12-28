// Fazowanie wypukłych krawędzi siatki (wierzchołki w mm). Krawędź, przy której zaczyna się inna bryła, zostaje ostra: nie ma rowków na łączeniach ścian.
export function fazuj(P, I, b, zajete, prog = .64) {
  const nt = I.length / 3, N = new Float64Array(nt * 3), A = new Float64Array(nt);
  for (let t = 0; t < nt; t++) {
    const [a, c, d] = [I[t * 3] * 3, I[t * 3 + 1] * 3, I[t * 3 + 2] * 3];
    const u = [P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]], v = [P[d] - P[a], P[d + 1] - P[a + 1], P[d + 2] - P[a + 2]];
    const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1;
    A[t] = l; N[t * 3] = n[0] / l; N[t * 3 + 1] = n[1] / l; N[t * 3 + 2] = n[2] / l;
  }
  const dot = (s, t) => N[s * 3] * N[t * 3] + N[s * 3 + 1] * N[t * 3 + 1] + N[s * 3 + 2] * N[t * 3 + 2];
  const E = new Map(), nv = P.length / 3;
  for (let t = 0; t < nt; t++) for (let j = 0; j < 3; j++) { const p = I[t * 3 + j], q = I[t * 3 + (j + 1) % 3], k = p < q ? p * nv + q : q * nv + p; const e = E.get(k); if (e) e.push([t, p, q]); else E.set(k, [[t, p, q]]); }
  const gr = Int32Array.from({ length: nt }, (_, i) => i), zn = i => { while (gr[i] !== i) i = gr[i] = gr[gr[i]]; return i; };
  for (const e of E.values()) if (e.length === 2 && dot(e[0][0], e[1][0]) > .9995) gr[zn(e[0][0])] = zn(e[1][0]);
  const faz = [], prz = new Map(), dodaj = (v, g, d) => { const k = v + '|' + g, a = prz.get(k); if (!a) prz.set(k, [d]); else if (!a.some(q => q[0] * d[0] + q[1] * d[1] + q[2] * d[2] > .99)) a.push(d); };
  const wez = (v) => [P[v * 3], P[v * 3 + 1], P[v * 3 + 2]];
  for (const e of E.values()) {
    if (e.length !== 2 || e[0][1] !== e[1][2]) continue;
    const [s, p, q] = e[0], t = e[1][0];
    if (dot(s, t) > prog) continue;
    const a = wez(p), c = wez(q), L = Math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2]); if (L < b * 4) continue;
    const d = [(c[0] - a[0]) / L, (c[1] - a[1]) / L, (c[2] - a[2]) / L], ns = [N[s * 3], N[s * 3 + 1], N[s * 3 + 2]], nq = [N[t * 3], N[t * 3 + 1], N[t * 3 + 2]];
    const cr = (n, d) => [n[1] * d[2] - n[2] * d[1], n[2] * d[0] - n[0] * d[2], n[0] * d[1] - n[1] * d[0]];
    const ws = cr(ns, d), wt = cr(nq, d).map(x => -x);             // do środka obu płaszczyzn
    if (nq[0] * ws[0] + nq[1] * ws[1] + nq[2] * ws[2] > -.05) continue;  // krawędź wklęsła
    if (zajete?.(a, c, ns, nq)) continue;
    faz.push([p, q, zn(s), zn(t)]); for (const v of [p, q]) { dodaj(v, zn(s), ws); dodaj(v, zn(t), wt); }
  }
  if (!faz.length) return [P, I];
  const oP = [], oI = [], nr = new Map(), kat = new Map();
  const w = (v, g) => { const k = v + '|' + g; let i = nr.get(k); if (i !== undefined) return i; const x = wez(v); for (const d of prz.get(k) ?? []) { x[0] += d[0] * b; x[1] += d[1] * b; x[2] += d[2] * b; } i = oP.length / 3; nr.set(k, i); oP.push(...x); return i; };
  for (let t = 0; t < nt; t++) { const g = zn(t); oI.push(w(I[t * 3], g), w(I[t * 3 + 1], g), w(I[t * 3 + 2], g)); }
  for (const [p, q, g, h] of faz) { oI.push(w(q, g), w(p, g), w(p, h), w(q, g), w(p, h), w(q, h)); for (const [v, x, y] of [[p, g, h], [q, h, g]]) { if (!kat.has(v)) kat.set(v, []); kat.get(v).push([x, y]); } }
  for (const [v, L] of kat) if (L.length > 2) { const c = [L[0]]; const R = L.slice(1); while (R.length) { const i = R.findIndex(r => r[0] === c.at(-1)[1]); if (i < 0) break; c.push(R.splice(i, 1)[0]); } for (let i = 1; i < c.length - 1; i++) oI.push(w(v, c[0][0]), w(v, c[i + 1][0]), w(v, c[i][0])); }
  return [Float32Array.from(oP), Uint32Array.from(oI)];
}
