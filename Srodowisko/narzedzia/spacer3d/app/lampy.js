// Lampy domu i ogrodu z punktów projektu. Ten sam zestaw służy do pieczenia odbić (pieczenie.mjs) i do światła bezpośredniego w aplikacji.
export const BARWA = [1, .76, .50];                       // ok. 3000 K względem bieli kamery ok. 4500 K
// pomieszczenia bez okna i garaż: światło pali się w nich także w dzień (osobny zestaw odbić)
export const BEZ_OKIEN = new Set(['1.02', '1.06', '1.08', '1.12', '1.13', '1.14', '1.15', '2.01', '2.07']);
const cl = (v, a, b) => Math.min(b, Math.max(a, v));
export function lampy(pokoje, punkty, O) {
  const R = [];
  for (const p of pokoje) {
    const L = punkty.filter(q => q.p === p.id && (q.g === 'L' || q.g === 'LED') && q.x > p.b[0] - .3 && q.x < p.b[2] + .3), n = Math.min(4, Math.max(1, Math.round(p.a / 9)));
    const A = L.length ? L : [{ x: (p.b[0] + p.b[2]) / 2, y: (p.b[1] + p.b[3]) / 2, z: p.z[0] + 2.4 }], m = Math.min(n, A.length);
    let C = Array.from({ length: m }, (_, i) => ({ ...A[Math.floor(i * A.length / m)] }));
    for (let it = 0; it < 8; it++) {
      const s = C.map(() => [0, 0, 0, 0]);
      for (const q of A) { let b = 0, bd = 1e9; C.forEach((c, i) => { const d = (c.x - q.x) ** 2 + (c.y - q.y) ** 2; if (d < bd) { bd = d; b = i; } }); const t = s[b]; t[0] += q.x; t[1] += q.y; t[2] += q.z; t[3]++; }
      C = C.map((c, i) => s[i][3] ? { x: s[i][0] / s[i][3], y: s[i][1] / s[i][3], z: s[i][2] / s[i][3] } : c);
    }
    const moc = 4.2 * Math.sqrt(p.a) / C.length + 1.2;
    for (const c of C) R.push({ c: BEZ_OKIEN.has(p.id) ? 1 : 0, p: [cl(c.x, p.b[0] + .35, p.b[2] - .35), Math.min(Math.max(c.z, p.z[0] + 1.9), p.z[1] - .22), -cl(c.y, p.b[1] + .35, p.b[3] - .35)], m: moc, b: [[p.b[0] - .12, p.z[0] - .1, -p.b[3] - .12], [p.b[2] + .12, p.z[1] + .4, -p.b[1] + .12]], pok: p.id, k: +(p.id[0] === '2') });
  }
  const B = [[-60, -1, -40], [80, 3.3, 60]], dod = (x, y, z, m) => R.push({ p: [x, z, -y], m, b: B });
  for (const q of O.oprawy) { const e = q.g === 'EL' || q.g === 'ELW'; dod(q.x + (e && q.x > 18 ? .3 : 0), q.y - (e && q.x < 18 ? .3 : 0), q.g === 'OG2' || q.g === 'OG3' ? .35 : q.z, Math.min(5, .5 + q.lm / 160)); }
  for (const l of O.linie) for (const q of l.p) { const a = q[0], b = q.at(-1), n = Math.min(3, Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 3))); for (let i = 0; i < n; i++) { const t = (i + .5) / n; dod(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, l.z - .1, 2.2); } }
  return R;
}
// rozsył: oprawa sufitowa świeci głównie w dół, trochę na boki
export const rozsyl = c => .12 + .88 * Math.min(1, Math.max(0, (c + .1) / .75));
