// Mały, szybki BVH (SAH, 12 koszy) na tablicach typowanych, tylko do pieczenia światła.
export class Bvh {
  constructor(V, I) {
    const n = I.length / 3, C = new Float32Array(n * 3), lo = new Float32Array(n * 3), hi = new Float32Array(n * 3), id = this.id = new Uint32Array(n);
    for (let t = 0; t < n; t++) { id[t] = t; for (let k = 0; k < 3; k++) { const a = V[I[t * 3] * 3 + k], b = V[I[t * 3 + 1] * 3 + k], c = V[I[t * 3 + 2] * 3 + k]; lo[t * 3 + k] = Math.min(a, b, c); hi[t * 3 + k] = Math.max(a, b, c); C[t * 3 + k] = (lo[t * 3 + k] + hi[t * 3 + k]) / 2; } }
    this.b = new Float32Array(n * 12 + 12); this.w = new Uint32Array(n * 4 + 4); let nw = 1;        // węzeł: 6 liczb; [dziecko|początek, liczba]
    const pole = (a) => { const x = a[3] - a[0], y = a[4] - a[1], z = a[5] - a[2]; return x < 0 ? 0 : x * y + y * z + z * x; }, K = 12;
    const st = [[0, 0, n]];
    while (st.length) {
      const [w, s, e] = st.pop(), bb = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], cb = bb.slice();
      for (let i = s; i < e; i++) for (let k = 0; k < 3; k++) { const t = id[i] * 3 + k; if (lo[t] < bb[k]) bb[k] = lo[t]; if (hi[t] > bb[k + 3]) bb[k + 3] = hi[t]; if (C[t] < cb[k]) cb[k] = C[t]; if (C[t] > cb[k + 3]) cb[k + 3] = C[t]; }
      this.b.set(bb, w * 6);
      let naj = (e - s) * pole(bb), os = -1, gdzie = 0;
      if (e - s > 2) for (let k = 0; k < 3; k++) {
        const r = cb[k + 3] - cb[k]; if (r < 1e-6) continue;
        const ko = Array.from({ length: K }, () => [1e9, 1e9, 1e9, -1e9, -1e9, -1e9, 0]);
        for (let i = s; i < e; i++) { const t = id[i] * 3, q = ko[Math.min(K - 1, (C[t + k] - cb[k]) / r * K | 0)]; q[6]++; for (let j = 0; j < 3; j++) { if (lo[t + j] < q[j]) q[j] = lo[t + j]; if (hi[t + j] > q[j + 3]) q[j + 3] = hi[t + j]; } }
        const zl = (a, b) => { for (let j = 0; j < 3; j++) { if (b[j] < a[j]) a[j] = b[j]; if (b[j + 3] > a[j + 3]) a[j + 3] = b[j + 3]; } a[6] += b[6]; };
        const L = [], a = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9, 0]; for (let i = 0; i < K - 1; i++) { zl(a, ko[i]); L.push(a[6] * pole(a)); }
        const p = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9, 0]; for (let i = K - 1; i > 0; i--) { zl(p, ko[i]); const c = L[i - 1] + p[6] * pole(p) + pole(bb) * .5; if (c < naj && p[6] && p[6] < e - s) { naj = c; os = k; gdzie = i; } }
      }
      if (os < 0) { this.w[w * 2] = s; this.w[w * 2 + 1] = e - s; continue; }
      let i = s, j = e - 1; const r = cb[os + 3] - cb[os]; while (i <= j) { if (Math.min(K - 1, (C[id[i] * 3 + os] - cb[os]) / r * K | 0) < gdzie) i++; else { const x = id[i]; id[i] = id[j]; id[j] = x; j--; } }
      this.w[w * 2] = nw; this.w[w * 2 + 1] = 0; st.push([nw, s, i], [nw + 1, i, e]); nw += 2;
    }
    this.T = new Float32Array(n * 9); for (let q = 0; q < n; q++) { const t = id[q], [a, b, c] = [I[t * 3] * 3, I[t * 3 + 1] * 3, I[t * 3 + 2] * 3]; for (let k = 0; k < 3; k++) { this.T[q * 9 + k] = V[a + k]; this.T[q * 9 + 3 + k] = V[b + k] - V[a + k]; this.T[q * 9 + 6 + k] = V[c + k] - V[a + k]; } }
    this.st = new Uint32Array(128); this.d = 0;
  }
  // numer trafionego trójkąta albo −1; odległość w this.d; dowolny = true: wystarczy pierwsze trafienie (cień)
  promien(ox, oy, oz, dx, dy, dz, max, dowolny) {
    const { b, w, T, st } = this, ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); let sp = 0, naj = max, tr = -1; st[sp++] = 0;
    while (sp) {
      const q = st[--sp], c = w[q * 2 + 1];
      if (c) {
        for (let i = w[q * 2], e = i + c; i < e; i++) {
          const o = i * 9, ax = T[o + 3], ay = T[o + 4], az = T[o + 5], bx = T[o + 6], by = T[o + 7], bz = T[o + 8], px = dy * bz - dz * by, py = dz * bx - dx * bz, pz = dx * by - dy * bx, det = ax * px + ay * py + az * pz;
          if (det > -1e-10 && det < 1e-10) continue;
          const f = 1 / det, sx = ox - T[o], sy = oy - T[o + 1], sz = oz - T[o + 2], u = f * (sx * px + sy * py + sz * pz); if (u < 0 || u > 1) continue;
          const qx = sy * az - sz * ay, qy = sz * ax - sx * az, qz = sx * ay - sy * ax, v = f * (dx * qx + dy * qy + dz * qz); if (v < 0 || u + v > 1) continue;
          const t = f * (bx * qx + by * qy + bz * qz); if (t > 1e-4 && t < naj) { naj = t; tr = i; if (dowolny) return 0; }
        }
        continue;
      }
      const l = w[q * 2]; let tl = 1e9, tp = 1e9;
      for (let k = 0; k < 2; k++) { const o = (l + k) * 6, x0 = (b[o] - ox) * ix, x1 = (b[o + 3] - ox) * ix, y0 = (b[o + 1] - oy) * iy, y1 = (b[o + 4] - oy) * iy, z0 = (b[o + 2] - oz) * iz, z1 = (b[o + 5] - oz) * iz; let a = x0 < x1 ? x0 : x1, e = x0 < x1 ? x1 : x0; const c0 = y0 < y1 ? y0 : y1, c1 = y0 < y1 ? y1 : y0, d0 = z0 < z1 ? z0 : z1, d1 = z0 < z1 ? z1 : z0; if (c0 > a) a = c0; if (c1 < e) e = c1; if (d0 > a) a = d0; if (d1 < e) e = d1; if (e >= a && e >= 0 && a < naj) { if (k) tp = a; else tl = a; } }
      if (tl < 1e9 && tp < 1e9) { if (tl < tp) { st[sp++] = l + 1; st[sp++] = l; } else { st[sp++] = l; st[sp++] = l + 1; } } else if (tl < 1e9) st[sp++] = l; else if (tp < 1e9) st[sp++] = l + 1;
    }
    this.d = naj; return tr < 0 ? -1 : this.id[tr];
  }
}
