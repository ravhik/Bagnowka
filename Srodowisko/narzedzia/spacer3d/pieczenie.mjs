// Globalne oświetlenie: śledzenie promieni od sond w siatce 0,3 m, 5 odbić światła. Zestawy: niebo (biała kopuła o radiancji 1), 9 położeń słońca (E = 1 prostopadle), lampy, lampy pomieszczeń bez okien.
// Wynik gi.bin: na sondę i zestaw 3 bajty barwy (pierwiastek 4. stopnia) i 3 bajty kierunku (SH rzędu 1). Ok. 1 min na 8 wątkach.
import fs from 'node:fs';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import * as THREE from 'three';
import { Bvh } from './bvh.mjs';
import { lampy, BARWA, rozsyl } from './app/lampy.js';

export const SIATKA = { p: [-1.35, -.12, -1.65], s: .3, n: [69, 26, 69] }, GODZ = [5, 7, 9, 11, 13, 15, 17, 19, 20.4];
const NR = +(process.env.NR ?? 192), ODB = 5, W = 8, B = new URL('../../_build/spacer3d/', import.meta.url);
const slonce = h => { const lat = .9273, dec = .409, H = (h - 12.5) * Math.PI / 12, al = Math.asin(Math.sin(lat) * Math.sin(dec) + Math.cos(lat) * Math.cos(dec) * Math.cos(H)), az = Math.atan2(-Math.cos(dec) * Math.sin(H), Math.sin(dec) * Math.cos(lat) - Math.cos(dec) * Math.sin(lat) * Math.cos(H)); return [Math.cos(al) * Math.sin(az), Math.sin(al), -Math.cos(al) * Math.cos(az)]; };
const ALB = { tynk: '#e6e1d6', elewacja: '#efeee8', beton: '#a5a39e', dab: '#b98f60', panel: '#c4a57f', gres: '#cbc5ba', gres60: '#b9b7b1', pu: '#c2c3c1', drewnokon: '#c9a572', lamele: '#a5734a', drewno: '#a8774b', drewno2: '#876547', trawnik: '#5a7434', laka: '#7a8649', rozchodnik: '#66733f', kora: '#4a3426', koraplac: '#866440', zwir: '#96918a', grys: '#c8c0b2', ziemia: '#40302a', piasek: '#dcc69c', asfalt: '#58585a', kostka: '#606163', plyty: '#adaca8', taras: '#aaa296', bloczek: '#bab9b5', blacha: '#33393e', papa: '#55575a' };
const NS = GODZ.length + 3, { n: [NX, NY, NZ], s: KR, p: [PX, PY, PZ] } = SIATKA, NP = NX * NY * NZ;

function wczytaj() {
  const J = JSON.parse(fs.readFileSync(new URL('scena.json', B))), b = fs.readFileSync(new URL('scena.bin', B)), a = b.buffer.slice(b.byteOffset, b.byteOffset + b.length);
  return { V: new Float32Array(a, 0, J.v), I: new Uint32Array(a, J.v * 4, J.i), M: new Uint8Array(a, (J.v + J.i) * 4), mat: J.mat };
}

if (isMainThread) {
  const t0 = Date.now(), vol = new SharedArrayBuffer(NP * NS * 6 * 4), nowy = new SharedArrayBuffer(NP * NS * 6 * 4), wazne = new SharedArrayBuffer(NP), wid = new SharedArrayBuffer(NP);
  const J = f => JSON.parse(fs.readFileSync(new URL(f, B))), dom = J('dom.json'), og = J('ogrod.json');
  const LL = lampy(dom.pokoje, dom.punkty, og);
  const wat = Array.from({ length: W }, (_, i) => new Worker(new URL(import.meta.url), { workerData: { i, vol, nowy, wazne, wid, LL } }));
  const faza = m => Promise.all(wat.map(w => new Promise((ok, zle) => { w.once('message', ok); w.once('error', zle); if (m) w.postMessage(m); })));
  await faza();
  const st = await (async () => { const r = wat.map(w => new Promise((ok, zle) => { w.once('message', ok); w.once('error', zle); })); wat.forEach(w => w.postMessage('strzel')); return Promise.all(r); })();
  console.log('promienie', ((Date.now() - t0) / 1000).toFixed(1), 's; punktów powierzchni', st.reduce((a, b) => a + b, 0));
  const V = new Float32Array(vol), N = new Float32Array(nowy), Wa = new Uint8Array(wazne);
  for (let o = 0; o <= ODB; o++) {
    await faza('zbierz');
    // sondy w murach dostają wartość ważnych sąsiadów, żeby ciemność nie przeciekała na ściany
    const ok = Uint8Array.from(Wa);
    for (let it = 0; it < 3; it++) { const zm = []; for (let i = 0; i < NP; i++) if (!ok[i]) { const x = i % NX, y = (i / NX | 0) % NY, z = i / NX / NY | 0, s = []; for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) { const X = x + a, Y = y + b, Z = z + c; if (X >= 0 && Y >= 0 && Z >= 0 && X < NX && Y < NY && Z < NZ) { const j = X + NX * (Y + NY * Z); if (ok[j]) s.push(j); } } if (s.length) { for (let k = 0; k < NS * 6; k++) { let q = 0; for (const j of s) q += N[j * NS * 6 + k]; N[i * NS * 6 + k] = q / s.length; } zm.push(i); } } for (const i of zm) ok[i] = 1; }
    V.set(N);
  }
  // odszumianie: średnia z sąsiadami, których sonda widzi (promień nie trafia w ścianę), więc światło nie przechodzi przez mur
  const Wi = new Uint8Array(wid), KI = [1, NX, NX * NY];
  for (let it = 0; it < 4; it++) {
    N.set(V);
    for (let i = 0; i < NP; i++) { const s = []; for (let k = 0; k < 3; k++) { if (Wi[i] >> k & 1) s.push(i + KI[k]); if (i >= KI[k] && Wi[i - KI[k]] >> k & 1) s.push(i - KI[k]); } if (!s.length) continue; const w = .6 / s.length; for (let e = 0; e < NS * 6; e++) { let q = 0; for (const j of s) q += N[j * NS * 6 + e]; V[i * NS * 6 + e] = N[i * NS * 6 + e] * .4 + q * w; } }
  }
  wat.forEach(w => w.terminate());
  const maks = Array.from({ length: NS }, () => 0), wy = Buffer.alloc(NP * NS * 6);
  for (let s = 0; s < NS; s++) { const q = []; for (let i = 0; i < NP; i += 3) q.push(Math.max(V[(i * NS + s) * 6], V[(i * NS + s) * 6 + 1])); q.sort((a, b) => a - b); maks[s] = q[Math.floor(q.length * .9995)] * 1.05; }
  for (let s = 0; s < NS; s++) for (let i = 0; i < NP; i++) { const a = (i * NS + s) * 6, sr = (V[a] + V[a + 1] + V[a + 2]) / 3 || 1e-9; for (let c = 0; c < 3; c++) { wy[(s * 6 + c) * NP + i] = Math.min(255, Math.round(Math.sqrt(Math.sqrt(Math.max(0, V[a + c]) / maks[s])) * 255)); wy[(s * 6 + 3 + c) * NP + i] = Math.round(Math.max(-1, Math.min(1, V[a + 3 + c] / sr / 2)) * 63) + 64; } }
  fs.writeFileSync(new URL('gi.bin', B), wy);
  fs.writeFileSync(new URL('gi.json', B), JSON.stringify({ ...SIATKA, godz: GODZ, maks }));
  // kontrola: niebo w otwartym ogrodzie ≈ π, wnętrza jaśniejsze przy oknach niż w głębi, brak NaN
  const w = (x, y, z, s) => { const i = Math.round((x - PX) / KR) + NX * (Math.round((z - PY) / KR) + NY * Math.round((-y - PZ) / KR)); return V[(i * NS + s) * 6 + 1]; };
  const op = { 'ogród (niebo, ok. π)': w(8.5, -18.6, 1.6, 0), 'salon przy oknie': w(11.4, -16.9, 1.3, 0), 'salon w głębi': w(11.4, -13.8, 1.3, 0), 'pod pergolą': w(4, -15.5, 1.5, 0), 'hol 1.02': w(12.8, -9.2, 1.5, 0), 'salon, słońce 13:00': w(11.4, -16, 1.0, 5), 'salon, lampy': w(11.4, -15, 1.2, NS - 2) };
  for (const [k, v] of Object.entries(op)) console.log(' ', k.padEnd(24), v.toFixed(3));
  if (V.some(Number.isNaN) || !(op['salon przy oknie'] > op['salon w głębi']) || Math.abs(op['ogród (niebo, ok. π)'] - 1.7) > 1.6) { console.error('BŁĄD: pieczenie nie przeszło kontroli'); process.exit(1); }
  console.log('sondy', NP, 'ważne', Wa.reduce((a, b) => a + b, 0), '| razem', ((Date.now() - t0) / 1000).toFixed(1), 's');
} else {
  const { i: nr, LL } = workerData, { V, I, M, mat } = wczytaj();
  const bvh = new Bvh(V, I), nor = t => { const [a, b, c] = [I[t * 3] * 3, I[t * 3 + 1] * 3, I[t * 3 + 2] * 3], u = [V[b] - V[a], V[b + 1] - V[a + 1], V[b + 2] - V[a + 2]], v = [V[c] - V[a], V[c + 1] - V[a + 1], V[c + 2] - V[a + 2]], x = u[1] * v[2] - u[2] * v[1], y = u[2] * v[0] - u[0] * v[2], z = u[0] * v[1] - u[1] * v[0], l = Math.hypot(x, y, z) || 1; return { x: x / l, y: y / l, z: z / l }; };
  const vol = new Float32Array(workerData.vol), nowy = new Float32Array(workerData.nowy), wazne = new Uint8Array(workerData.wazne), wid = new Uint8Array(workerData.wid);
  const alb = mat.map(m => { const c = new THREE.Color(ALB[m] ?? (m[0] === '#' ? m : '#8a8a8a')); return [Math.min(.86, c.r), Math.min(.86, c.g), Math.min(.86, c.b)]; });
  const sl = GODZ.map(slonce), moje = []; for (let i = nr; i < NP; i += W) moje.push(i);
  // punkty powierzchni w komórkach 12 cm × kierunek normalnej: światło bezpośrednie liczone raz na punkt
  const PM = new Map(), pp = [], pn = [], pa = [], hit = new Int32Array(moje.length * NR), kier = new Float32Array(NR * 3);
  { const ga = Math.PI * (3 - Math.sqrt(5)); for (let r = 0; r < NR; r++) { const y = 1 - 2 * (r + .5) / NR, q = Math.sqrt(1 - y * y); kier.set([Math.cos(ga * r) * q, y, Math.sin(ga * r) * q], r * 3); } }
  let bez = null, z = nr * 7919 + 1; const los = () => { z = (z * 16807) % 2147483647; return z / 2147483647; };
  const obr = i => { let q = i + 1; const l = () => { q = (q * 48271) % 2147483647; return q / 2147483647; }; l(); const a = l() * 6.283, c = Math.cos(a), s = Math.sin(a); return [c, s]; };
  parentPort.on('message', m => {
    if (m === 'strzel') {
      moje.forEach((id, q) => {
        const x = PX + (id % NX) * KR, y = PY + ((id / NX | 0) % NY) * KR, zz = PZ + (id / NX / NY | 0) * KR, [c, s] = obr(id); let tyl = 0;
        for (let r = 0; r < NR; r++) {
          const dx = kier[r * 3] * c - kier[r * 3 + 2] * s, dy = kier[r * 3 + 1], dz = kier[r * 3] * s + kier[r * 3 + 2] * c;
          const h = bvh.promien(x, y, zz, dx, dy, dz, 400);
          if (h < 0) { hit[q * NR + r] = dy > -.02 ? -1 : -2; continue; }
          const n = nor(h), nd = n.x * dx + n.y * dy + n.z * dz, t = M[h], od = bvh.d;
          if (nd > 0 && od < .8) tyl++;
          const f = nd > 0 ? -1 : 1, P = { x: x + dx * od, y: y + dy * od, z: zz + dz * od }, ko = P.x > -.6 && P.x < 18.4 && P.z > -.4 && P.z < 18.2 && P.y > -.2 ? .14 : P.x > -8 && P.x < 26 && P.z > -8 && P.z < 36 ? .45 : 6, k = `${ko},${Math.round(P.x / ko)},${Math.round(P.y / ko)},${Math.round(P.z / ko)},${Math.round(n.x * f * 2)},${Math.round(n.y * f * 2)},${Math.round(n.z * f * 2)},${t}`;
          let j = PM.get(k); if (j === undefined) { j = pp.length / 3; PM.set(k, j); pp.push(P.x + n.x * f * .004, P.y + n.y * f * .004, P.z + n.z * f * .004); pn.push(n.x * f, n.y * f, n.z * f); pa.push(t); }
          hit[q * NR + r] = j;
        }
        wazne[id] = tyl < NR * .2 ? 1 : 0;
        for (let k = 0; k < 3; k++) { const q = [id % NX, (id / NX | 0) % NY, id / NX / NY | 0][k]; if (wazne[id] && q < SIATKA.n[k] - 1 && bvh.promien(x, y, zz, +(k === 0), +(k === 1), +(k === 2), KR, true) < 0) wid[id] |= 1 << k; }
      });
      const n = pa.length; bez = new Float32Array(n * NS);
      const widac = (x, y, z, dx, dy, dz, d) => bvh.promien(x, y, z, dx, dy, dz, d, true) < 0;
      for (let j = 0; j < n; j++) {
        const [x, y, zz] = [pp[j * 3], pp[j * 3 + 1], pp[j * 3 + 2]], [a, b, c] = [pn[j * 3], pn[j * 3 + 1], pn[j * 3 + 2]];
        sl.forEach((s, k) => { const d = a * s[0] + b * s[1] + c * s[2]; if (d > .01 && widac(x, y, zz, ...s, 90)) bez[j * NS + 1 + k] = d; });
        for (const l of LL) { const B0 = l.b[0], B1 = l.b[1]; if (x < B0[0] || y < B0[1] || zz < B0[2] || x > B1[0] || y > B1[1] || zz > B1[2]) continue; let dx = l.p[0] - x, dy = l.p[1] - y, dz = l.p[2] - zz; const d = Math.hypot(dx, dy, dz); if (d > 9 || d < .05) continue; dx /= d; dy /= d; dz /= d; const co = a * dx + b * dy + c * dz; if (co > 0 && widac(x, y, zz, dx, dy, dz, d - .12)) bez[j * NS + NS - (l.c ? 1 : 2)] += l.m * rozsyl(dy) * co / Math.max(.04, d * d); }
      }
      parentPort.postMessage(n);
    } else {
      const n = pa.length, rad = new Float32Array(n * NS * 3), q6 = NS * 6;
      for (let j = 0; j < n; j++) {
        const nx = pn[j * 3], ny = pn[j * 3 + 1], nz = pn[j * 3 + 2], fx = (pp[j * 3] + nx * .17 - PX) / KR, fy = (pp[j * 3 + 1] + ny * .17 - PY) / KR, fz = (pp[j * 3 + 2] + nz * .17 - PZ) / KR, A = alb[pa[j]];
        const inn = fx > 0 && fy > 0 && fz > 0 && fx < NX - 1 && fy < NY - 1 && fz < NZ - 1, E = new Float32Array(q6);
        if (inn) { const x = fx | 0, y = fy | 0, zz = fz | 0; let sw = 0; for (let k = 0; k < 8; k++) { const a = k & 1, b = k >> 1 & 1, c = k >> 2, i = x + a + NX * (y + b + NY * (zz + c)); const w = (a ? fx - x : 1 - fx + x) * (b ? fy - y : 1 - fy + y) * (c ? fz - zz : 1 - fz + zz) * (wazne[i] ? 1 : .02); sw += w; for (let e = 0; e < q6; e++) E[e] += vol[i * q6 + e] * w; } for (let e = 0; e < q6; e++) E[e] /= sw; }
        for (let s = 0; s < NS; s++) { const sr = (E[s * 6] + E[s * 6 + 1] + E[s * 6 + 2]) / 3 + 1e-9, ki = Math.max(0, 1 + (E[s * 6 + 3] * nx + E[s * 6 + 4] * ny + E[s * 6 + 5] * nz) / sr); const d = bez[j * NS + s], zew = inn ? 0 : s === 0 ? Math.PI * (.5 + .5 * ny) : 0; for (let c = 0; c < 3; c++) rad[(j * NS + s) * 3 + c] = A[c] / Math.PI * (d * (s >= NS - 2 ? BARWA[c] : 1) + E[s * 6 + c] * ki + zew); }
      }
      moje.forEach((id, q) => {
        const [c0, s0] = obr(id), A = new Float32Array(q6);
        for (let r = 0; r < NR; r++) {
          const h = hit[q * NR + r], dx = kier[r * 3] * c0 - kier[r * 3 + 2] * s0, dy = kier[r * 3 + 1], dz = kier[r * 3] * s0 + kier[r * 3 + 2] * c0;
          if (h < 0) { const L = h === -1 ? 1 : .15; for (let c = 0; c < 3; c++) A[c] += L; A[3] += L * dx; A[4] += L * dy; A[5] += L * dz; continue; }
          for (let s = 0; s < NS; s++) { const o = (h * NS + s) * 3, a = rad[o], b = rad[o + 1], c = rad[o + 2], l = (a + b + c) / 3, e = s * 6; A[e] += a; A[e + 1] += b; A[e + 2] += c; A[e + 3] += l * dx; A[e + 4] += l * dy; A[e + 5] += l * dz; }
        }
        for (let e = 0; e < q6; e++) nowy[id * q6 + e] = A[e] / NR * (e % 6 < 3 ? Math.PI : 2 * Math.PI);
      });
      parentPort.postMessage(1);
    }
  });
  parentPort.postMessage('ok');
}
