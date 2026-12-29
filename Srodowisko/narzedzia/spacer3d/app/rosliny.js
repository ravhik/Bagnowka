// Runo: trawnik z kafli źdźbeł 0,5 m (przy krawędzi 0,25 i 0,125 m) w trzech poziomach gęstości oraz kamyki w opaskach żwirowych; rysowane tylko blisko kamery.
import * as THREE from 'three';
import { los } from './tekstury.js';
import { podepnij } from './swiatlo.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), lin = c => { c /= 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; };
const wPl = (R, x, y) => { let c = false; for (const P of R) for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };

// kafel s × s metrów: n wygiętych źdźbeł wysokości ok. h; barwa od nasady do końca jak w wizualizacjach E6
function kafel(s, n, h, w, seg) {
  const P = [], N = [], C = [], I = [], A = [66, 92, 40].map(lin), B = [120, 148, 68].map(lin);
  for (let i = 0; i < n; i++) {
    const a = los() * 6.283, l = h * (.6 + .6 * los()), t0 = .35 * los() * 1.4, zg = .7 * los() * 1.3, ca = Math.cos(a), sa = Math.sin(a), q = .75 + los() * .5, z = .9 + los() * .2, o = P.length / 3, sucha = los() < .05;
    let x = (los() - .5) * s, y = 0, k = (los() - .5) * s;
    for (let j = 0; j <= seg; j++) {
      const u = j / seg, ww = w * (.7 + .6 * los()) * .5 * (1 - u) ** .7 + 1e-4, kt = t0 + zg * u;
      for (const e of j === seg ? [0] : [-1, 1]) { P.push(x - sa * ww * e, y, k + ca * ww * e); N.push(ca * .25 + e * -sa * .2, 1, sa * .25 + e * ca * .2); for (let c = 0; c < 3; c++) C.push((A[c] * (1 - u) * .8 + B[c] * u) * q * (c === 0 ? z : 1) * (sucha ? [1.5, 1.15, 1][c] : 1)); }
      x += Math.sin(kt) * ca * l / seg; k += Math.sin(kt) * sa * l / seg; y += Math.cos(kt) * l / seg;
    }
    for (let j = 0; j < seg; j++) { const b = o + j * 2; if (j === seg - 1) I.push(b, b + 1, b + 2); else I.push(b, b + 1, b + 3, b, b + 3, b + 2); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.normalizeNormals(); return g;
}

export function runo(og) {
  const grupa = new THREE.Group(), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), C = new THREE.Color(), O = V(0, 1, 0);
  const mat = p => podepnij(new THREE.MeshPhysicalMaterial({ side: THREE.DoubleSide, ...p }), { lisc: true, przeswit: !!p.vertexColors });
  // trawnik
  const mt = mat({ color: '#ffffff', vertexColors: true, roughness: .7, specularIntensity: .3 }), R = og.trawnik, X = R.flat().map(q => q[0]), Y = R.flat().map(q => q[1]), x0 = Math.min(...X), y0 = Math.min(...Y), kaf = [];
  const wsz = (x, y, s) => { for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) if (!wPl(R, x + (i / 4 - .5) * s, y + (j / 4 - .5) * s)) return false; return true; };
  const dziel = (x, y, s) => { if (wsz(x, y, s)) kaf.push([x, y, s, Math.floor(los() * 4) * Math.PI / 2, los()]); else if (s > .13) for (const a of [-1, 1]) for (const b of [-1, 1]) dziel(x + a * s / 4, y + b * s / 4, s / 2); };
  for (let i = 0; x0 + i * .5 < Math.max(...X); i++) for (let j = 0; y0 + j * .5 < Math.max(...Y); j++) dziel(x0 + (i + .5) * .5, y0 + (j + .5) * .5, .5);
  const POZ = [[620, .0046, 2, 3.4], [170, .0092, 2, 8.5], [46, .02, 1, 17]], W = {};
  for (const s of [.5, .25, .125]) W[s] = POZ.map(([n, w, seg, z], l) => { const ile = kaf.filter(q => q[2] === s).length, i = new THREE.InstancedMesh(kafel(s, Math.max(3, Math.round(n * (s / .5) ** 2)), .056, w, seg), mt, Math.max(1, Math.min(ile, l === 2 ? 4200 : l ? 1300 : 420))); i.max = i.count; i.count = 0; i.frustumCulled = false; i.receiveShadow = true; i.raycast = () => {}; grupa.add(i); return i; });
  // kamyki
  const pola = [], kam = new THREE.IcosahedronGeometry(1, 1), kp = kam.attributes.position, n0 = {}; for (let i = 0; i < kp.count; i++) { const k = [0, 1, 2].map(j => kp.array[i * 3 + j].toFixed(2)).join(), f = n0[k] ??= .8 + los() * .35; for (let j = 0; j < 3; j++) kp.array[i * 3 + j] *= f; } kam.computeVertexNormals();
  const mk = mat({ color: '#ffffff', roughness: .82 });
  { const X = og.zwir.flat().map(q => q[0]), Y = og.zwir.flat().map(q => q[1]), B = 3, x0 = Math.min(...X), y0 = Math.min(...Y);
    for (let i = 0; x0 + i * B < Math.max(...X); i++) for (let j = 0; y0 + j * B < Math.max(...Y); j++) {
      const L = []; for (let k = 0; k < 220 * B * B; k++) { const x = x0 + (i + los()) * B, y = y0 + (j + los()) * B; if (wPl(og.zwir, x, y)) L.push([x, y]); }
      if (!L.length) continue;
      const m = new THREE.InstancedMesh(kam, mk, L.length);
      L.forEach(([x, y], k) => { const s = .009 + los() * los() * .02; C.setHSL(.09, .03 + los() * .1, .42 + los() * .38); m.setMatrixAt(k, M.compose(V(x, -.095 + s * .25, -y), Q.setFromEuler(E.set(los() * .6, los() * 6.283, los() * .6)), V(s * 1.3, s * .75, s))); m.setColorAt(k, C); });
      m.receiveShadow = true; m.visible = false; m.computeBoundingSphere(); m.raycast = () => {}; grupa.add(m); pola.push({ m, n: L.length, c: V(x0 + (i + .5) * B, 0, -(y0 + (j + .5) * B)) });
    } }
  let ost = null;
  return { grupa, ustaw(p, q, kier, pol) {
    for (const { m, n, c } of pola) { const k = q ? Math.min(1, Math.max(0, 1.25 - p.distanceTo(c) / (9 * (q === 2 ? 1 : .7)))) * (q === 2 ? 1 : .45) : 0; m.count = Math.floor(n * k); m.visible = m.count > 0; }
    if (ost && ost.q === q && ost.p.distanceToSquared(p) < .06 && ost.kier.dot(kier) > .985) return; ost = { p: p.clone(), q, kier: kier.clone() };
    const kx = kier.x, ky = -kier.z, kd = Math.hypot(kx, ky), prog = kd < .75 ? -2 : Math.cos(Math.min(3.1, pol + .3));                    // kafle poza polem widzenia są pomijane
    const sk = [0, .62, 1][q], n = {}; for (const s in W) n[s] = [0, 0, 0];
    if (sk && p.y < 9) for (const [x, y, s, o, r] of kaf) {
      const d = Math.hypot(x - p.x, y + p.z, p.y * .6) / sk, l = d < POZ[0][3] ? 0 : d < POZ[1][3] ? 1 : d < POZ[2][3] ? 2 : -1; if (l < 0) continue;
      const dx = x - p.x, dy = y + p.z, e = Math.hypot(dx, dy); if (e > 1.5 && (dx * kx + dy * ky) / (e * kd) < prog) continue;
      const i = W[s][l], j = n[s][l]; if (j >= i.max) continue; n[s][l]++;
      const h = (.86 + r * .28) * Math.min(1, Math.max(.15, (POZ[2][3] - d) / 5)); i.setMatrixAt(j, M.compose(V(x, -.094, -y), Q.setFromAxisAngle(O, o), V(1, h, 1)));
    }
    for (const s in W) W[s].forEach((i, l) => { i.count = n[s][l]; i.visible = i.count > 0; i.instanceMatrix.needsUpdate = true; });
  } };
}
