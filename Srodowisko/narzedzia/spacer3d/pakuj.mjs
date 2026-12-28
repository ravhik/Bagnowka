// Upraszczanie i kompresja siatek: _build/spacer3d/{dom,ogrod}.* → _build/spacer3d/paczka.{json,bin}. Położenia Int16 co 1 mm.
import fs from 'node:fs';
import { MeshoptSimplifier as S, MeshoptEncoder as E } from 'meshoptimizer';

await S.ready; await E.ready;
const B = new URL('../../_build/spacer3d/', import.meta.url);
const rd = f => fs.readFileSync(new URL(f, B));
const partie = new Map(), elementy = [];
let przed = 0, po = 0;

for (const src of ['dom', 'ogrod']) {
  const J = JSON.parse(rd(src + '.json'));
  const vb = rd(src + '.v.bin'), fb = rd(src + '.f.bin');
  const V = new Float32Array(vb.buffer.slice(vb.byteOffset, vb.byteOffset + vb.length)), F = new Uint32Array(fb.buffer.slice(fb.byteOffset, fb.byteOffset + fb.length));
  for (const e of J.el) {
    // zgrzanie wierzchołków na siatce 1 mm
    const m = new Map(), poz = [], ind = [];
    const nr = new Uint32Array(e.v[1]);
    for (let i = 0; i < e.v[1]; i++) {
      const o = (e.v[0] + i) * 3, q = [Math.round(V[o] * 1000), Math.round(V[o + 1] * 1000), Math.round(V[o + 2] * 1000)];
      const k = q.join();
      let j = m.get(k);
      if (j === undefined) { j = poz.length / 3; m.set(k, j); poz.push(...q); }
      nr[i] = j;
    }
    for (let t = 0; t < e.f[1]; t++) {
      const o = (e.f[0] + t) * 3, a = nr[F[o]], b = nr[F[o + 1]], c = nr[F[o + 2]];
      if (a !== b && b !== c && a !== c) ind.push(a, b, c);
    }
    if (!ind.length) continue;
    przed += e.f[1];
    let I = new Uint32Array(ind), P = new Float32Array(poz);
    const gladkie = ['sciany', 'stropy', 'podlogi', 'dach', 'konstrukcja', 'ogrod'].includes(e.w);
    if (!gladkie && I.length > 300 * 3) {              // drobne wyposażenie: odchyłka do 1,2 mm, gęste siatki do 2,5 mm
      const blad = I.length > 12000 * 3 ? 2.5 : 1.2;
      [I] = S.simplify(I, P, 3, 0, blad, ['ErrorAbsolute']);
    }
    if (!I.length) continue;
    po += I.length / 3;
    const kl = e.dyn ? null : [e.w, e.k, e.m].join('|');
    const id = elementy.length;
    elementy.push([e.n, e.p, e.w]);
    const klucz = kl ?? 'dyn' + id;
    if (!partie.has(klucz)) partie.set(klucz, { w: e.w, k: e.k, m: e.m, dyn: e.dyn, poz: [], ind: [], el: [] });
    const p = partie.get(klucz), re = new Map(), off = p.poz.length / 3;
    p.el.push([id, p.ind.length / 3]);
    for (const i of I) {
      let j = re.get(i);
      if (j === undefined) { j = re.size; re.set(i, j); p.poz.push(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); }
      p.ind.push(off + j);
    }
  }
}
const kaw = [], opis = [];
let off = 0;
const dopisz = u => { kaw.push(u); const o = off; off += u.length; return [o, u.length]; };
for (const p of partie.values()) {
  const n = p.poz.length / 3, a = new Int16Array(n * 4), s = Math.max(1, Math.ceil(p.poz.reduce((m, v) => Math.max(m, Math.abs(v)), 0) / 32000));  // duże płaszczyzny terenu: krok s mm
  for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) a[i * 4 + j] = Math.round(p.poz[i * 3 + j] / s);
  const v = E.encodeVertexBuffer(new Uint8Array(a.buffer), n, 8), f = E.encodeIndexBuffer(new Uint8Array(new Uint32Array(p.ind).buffer), p.ind.length, 4);
  opis.push({ w: p.w, k: p.k, m: p.m, dyn: p.dyn, s, n, i: p.ind.length, v: dopisz(v), f: dopisz(f), el: p.el });
}
fs.writeFileSync(new URL('paczka.bin', B), Buffer.concat(kaw));
fs.writeFileSync(new URL('paczka.json', B), JSON.stringify({ opis, elementy }));
console.log('trójkąty', przed, '→', po, '| partie', opis.length, '| MB', (off / 1e6).toFixed(1));
