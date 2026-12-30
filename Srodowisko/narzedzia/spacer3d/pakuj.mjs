// Upraszczanie, fazowanie i kompresja siatek: _build/spacer3d/{dom,ogrod}.* → paczka.{json,bin} (Int16, krok 1 mm) oraz scena.{json,bin} do pieczenia światła.
import fs from 'node:fs';
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { MeshoptSimplifier as S, MeshoptEncoder as E } from 'meshoptimizer';
import { fazuj } from './fazuj.mjs';

await S.ready; await E.ready;
const B = new URL('../../_build/spacer3d/', import.meta.url);
const rd = f => fs.readFileSync(new URL(f, B));
const TEREN = new Set(['laka', 'trawnik', 'kora', 'grys', 'zwir', 'kostka', 'plyty', 'taras', 'koraplac', 'asfalt', 'rozchodnik']);
const UKR = fs.existsSync(new URL('osprzet.json', B)) ? new Set(JSON.parse(rd('osprzet.json')).xray) : new Set();    // punkty ukryte (taśmy, puszki, czujniki podłogowe): tylko w X-Ray
const UKR_RE = /^(N[5-8]|TS\d+|TH0[23]|TK\d+|KT\d+|TP\d+|PR\d+|MAN\d+)\b/;    // P-333: czujniki ukryte w puszkach, napędy w maskownicach i manipulator w szafie tylko w X-Ray
const L = [], ZAST = JSON.parse(rd('pilot.json')).zast;      // bryły zastąpione modelami z Blendera: zostają w scenie do pieczenia sond, znikają z paczki
let przed = 0;
for (const src of ['dom', 'ogrod']) {
  const J = JSON.parse(rd(src + '.json')), vb = rd(src + '.v.bin'), fb = rd(src + '.f.bin');
  const V = new Float32Array(vb.buffer.slice(vb.byteOffset, vb.byteOffset + vb.length)), F = new Uint32Array(fb.buffer.slice(fb.byteOffset, fb.byteOffset + fb.length));
  const zl = new Set(ZAST[src]);
  for (const [nr_, e] of J.el.entries()) {
    const m = new Map(), poz = [], ind = [], nr = new Uint32Array(e.v[1]);          // zgrzanie wierzchołków na siatce 1 mm
    for (let i = 0; i < e.v[1]; i++) {
      const o = (e.v[0] + i) * 3, q = [Math.round(V[o] * 1000), Math.round(V[o + 1] * 1000), Math.round(V[o + 2] * 1000)], k = q.join();
      let j = m.get(k); if (j === undefined) { j = poz.length / 3; m.set(k, j); poz.push(...q); }
      nr[i] = j;
    }
    for (let t = 0; t < e.f[1]; t++) { const o = (e.f[0] + t) * 3, a = nr[F[o]], b = nr[F[o + 1]], c = nr[F[o + 2]]; if (a !== b && b !== c && a !== c) ind.push(a, b, c); }
    if (!ind.length) continue;
    przed += e.f[1];
    let I = new Uint32Array(ind); const P = new Float32Array(poz);
    if (!['sciany', 'stropy', 'podlogi', 'dach', 'konstrukcja', 'ogrod'].includes(e.w) && I.length > 900) [I] = S.simplify(I, P, 3, 0, I.length > 36000 ? 2.5 : 1.2, ['ErrorAbsolute']);
    if (!I.length) continue;
    let ob = 0;                                                                        // ściany mają patrzeć na zewnątrz bryły
    for (let t = 0; t < I.length; t += 3) { const [a, b, c] = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3]; ob += P[a] * (P[b + 1] * P[c + 2] - P[b + 2] * P[c + 1]) - P[a + 1] * (P[b] * P[c + 2] - P[b + 2] * P[c]) + P[a + 2] * (P[b] * P[c + 1] - P[b + 1] * P[c]); }
    if (ob < 0 && !TEREN.has(e.m)) for (let t = 0; t < I.length; t += 3) { const x = I[t + 1]; I[t + 1] = I[t + 2]; I[t + 2] = x; }
    L.push({ e, P, I, zast: zl.has(nr_), x: +(src === 'dom' && (UKR.has(nr_) || e.w === 'osprzet' && UKR_RE.test(e.n))) });
  }
}
// scena do pieczenia: bez szyb i bez skrzydeł drzwi wewnętrznych (pieczone jako otwarte)
const sp = [], si = [], sm = [], mat = [];
for (const { e, P, I } of L) {
  if (e.m === 'szklo' || e.dyn && /^(D-|E06|E13|KB-2)/.test(e.n)) continue;
  { const a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; for (let i = 0; i < P.length; i++) { a[i % 3] = Math.min(a[i % 3], P[i]); b[i % 3] = Math.max(b[i % 3], P[i]); } if (Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) < 120) continue; }
  let J2 = I; if (!TEREN.has(e.m) && I.length > 300) [J2] = S.simplify(I, P, 3, 0, 8, ['ErrorAbsolute']);
  const o = sp.length / 3; for (let i = 0; i < P.length; i += 3) sp.push(P[i] / 1000, P[i + 2] / 1000, -P[i + 1] / 1000);
  let k = mat.indexOf(e.m); if (k < 0) k = mat.push(e.m) - 1;
  for (const i of J2) si.push(o + i); for (let i = 0; i < J2.length / 3; i++) sm.push(k);
}
const Sp = new Float32Array(sp), Si = new Uint32Array(si), Sm = new Uint8Array(sm);
fs.writeFileSync(new URL('scena.bin', B), Buffer.concat([Sp, Si, Sm].map(a => Buffer.from(a.buffer, a.byteOffset, a.byteLength))));
fs.writeFileSync(new URL('scena.json', B), JSON.stringify({ v: sp.length, i: si.length, mat }));
const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(Sp, 3)); g.setIndex(new THREE.BufferAttribute(Si.slice(), 1));
const bvh = new MeshBVH(g), ray = new THREE.Ray(); ray.direction.set(.41, .37, .833).normalize();
const wBryle = (x, y, z) => { ray.origin.set(x / 1000, z / 1000, -y / 1000); const h = bvh.raycastFirst(ray, THREE.DoubleSide); return !!h && h.face.normal.dot(ray.direction) > 0; };
const zajete = (a, c, n, q) => [.12, .5, .88].some(t => { const m = a.map((v, i) => v + (c[i] - v) * t), d = 6; return wBryle(...m.map((v, i) => v + q[i] * d - n[i] * d)) || wBryle(...m.map((v, i) => v + n[i] * d - q[i] * d)); });

const PKT = JSON.parse(fs.readFileSync(new URL('smart.json', B))).punkty;               // punkt świetlny → obwód
const partie = new Map(), elementy = [], FAZ = { sciany: 5, wyposazenie: 3, urzadzenia: 4, stolarka: 2, ogrod: 4, konstrukcja: 5 };
// klasa wykończenia koloru z IFC: t tkanina, c ceramika, s stal nierdzewna, l lustro, a lakier samochodowy
const okna = [], klasa = ({ m, n, w }) => {
  if (m[0] !== '#' || w === 'ogrod') return m;
  const c = new THREE.Color(m), h = c.getHSL({}), N = n.toLowerCase();
  if (w === 'stropy') return 'tynk';                                // spód płyty tynkowany i malowany, bez sufitów podwieszanych
  if (/^#(e1e0db)$/.test(m)) return m + '~l';
  if (/^#(babab6|b9bcbe|a9adb0|cbd0cc)$/.test(m)) return m + '~s';
  if (/gres|przedścianka/.test(N) && /^#(d9d3c8|d9cdbc)$/.test(m)) return m + '~g';
  if (/^auto-/.test(N) && h.s > .15 || /^auto-/.test(N) && h.l > .6) return m + '~a';
  if (h.l > .14 && /sofa|kanap|fotel|krzes|poduch|łóżk|rama bez|puf|zasłon|dywan|runo|oparcie tap|siedzisko nad|materac|ręcznik/.test(N)) return m + '~t';
  if (h.l > .82 && /miska wc|umywalk|wann|zlewozm|filiżan|kubki|wc3/.test(N)) return m + '~c';
  return m;
};
let po = 0, sfaz = 0; const zawiasy = [];
for (const q of L) {
  const { e } = q; let { P, I } = q; if (e.dyn && !zawiasy.some(z => z[0] === e.n && z[1] === e.k)) zawiasy.push([e.n, e.k, e.dyn]); if (q.zast) continue;
  const mi = [1e9, 1e9, 1e9], ma = [-1e9, -1e9, -1e9]; for (let i = 0; i < P.length; i++) { mi[i % 3] = Math.min(mi[i % 3], P[i]); ma[i % 3] = Math.max(ma[i % 3], P[i]); }
  const w = ma.map((v, i) => v - mi[i]).sort((a, b) => a - b), b = Math.min(FAZ[e.w] ?? 0, Math.floor(w[0] * .2));
  if (b >= 1 && I.length < 9000 && !TEREN.has(e.m) && e.m !== 'szklo') { const n = I.length; [P, I] = fazuj(P, I, b, zajete); if (I.length > n) sfaz++; }
  po += I.length / 3;
  const id = elementy.length; elementy.push([e.n, e.p, e.w]);
  const m = klasa(e), ob = e.w === 'osprzet' && /^#(fff2dc|ffe2b2)/.test(m) ? PKT[e.n.split(' ')[0]] : undefined, klucz = e.dyn ? 'dyn' + id : [e.w, e.k, m, q.x, ob].join('|');
  if (e.m === 'szklo' && e.w === 'stolarka') okna.push([...mi, ...ma].map(v => v / 1000));
  if (!partie.has(klucz)) partie.set(klucz, { w: e.w, k: e.k, m, ob, x: q.x, dyn: e.dyn, poz: [], ind: [], el: [] });
  const p = partie.get(klucz), re = new Map(), off = p.poz.length / 3;
  p.el.push([id, p.ind.length / 3]);
  for (const i of I) { let j = re.get(i); if (j === undefined) { j = re.size; re.set(i, j); p.poz.push(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); } p.ind.push(off + j); }
}
const kaw = [], opis = []; let off = 0;
const dopisz = u => { kaw.push(u); const o = off; off += u.length; return [o, u.length]; };
for (const p of partie.values()) {
  const n = p.poz.length / 3, a = new Int16Array(n * 4), s = Math.max(1, Math.ceil(p.poz.reduce((m, v) => Math.max(m, Math.abs(v)), 0) / 32000));  // duże płaszczyzny terenu: krok s mm
  for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) a[i * 4 + j] = Math.round(p.poz[i * 3 + j] / s);
  opis.push({ w: p.w, k: p.k, m: p.m, ob: p.ob, x: p.x || undefined, dyn: p.dyn, s, n, i: p.ind.length, v: dopisz(E.encodeVertexBuffer(new Uint8Array(a.buffer), n, 8)), f: dopisz(E.encodeIndexBuffer(new Uint8Array(new Uint32Array(p.ind).buffer), p.ind.length, 4)), el: p.el });
}
fs.writeFileSync(new URL('paczka.bin', B), Buffer.concat(kaw));
fs.writeFileSync(new URL('paczka.json', B), JSON.stringify({ opis, elementy, okna, zawiasy }));
console.log('trójkąty', przed, '→', po, '| sfazowane elementy', sfaz, '| partie', opis.length, '| MB', (off / 1e6).toFixed(1));
