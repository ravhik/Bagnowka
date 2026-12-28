// Roślinność generowana proceduralnie z planu nasadzeń E6; wielkość wg wieku nasadzeń (0, 5, 10, 20 lat).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { lisc, los } from './tekstury.js';
import { podepnij } from './swiatlo.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
// karty liści w bryle: f(a) → punkt na jednostkowej koronie (x, z ∈ ±0,5; y ∈ 0…1)
function karty(n, bok, f) {
  const P = [], N = [], T = [], I = [], m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < n; i++) {
    const { p, c } = f(i / n);
    e.set((los() - .5) * 2.2, los() * 6.283, (los() - .5) * 2.2); q.setFromEuler(e);
    const b = bok * (.7 + los() * .6), nn = p.clone().sub(c).normalize(), o = P.length / 3;
    for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
      const w = V((u - .5) * b, (v - .5) * b, 0).applyQuaternion(q).add(p);
      P.push(w.x, w.y, w.z); N.push(nn.x, nn.y + .35, nn.z); T.push(u, v);
    }
    I.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  return geo(P, N, T, I);
}
function geo(P, N, T, I) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I);
  g.normalizeNormals();
  return g;
}
const kula = (dno, x = .5) => () => { const a = los() * 6.283, u = los() * 2 - 1, r = Math.cbrt(.35 + .65 * los()), s = Math.sqrt(1 - u * u); const h = (1 - dno) / 2, c = V(0, dno + h, 0); return { p: V(Math.cos(a) * s * r * x * .92, c.y + u * r * h * .94, Math.sin(a) * s * r * x * .92), c }; };
const jajo = dno => t => { const y = los(), r = Math.sin(Math.PI * Math.pow(y, .62)) * .5 * (.5 + .5 * Math.sqrt(los())), a = los() * 6.283; return { p: V(Math.cos(a) * r, dno + y * (1 - dno) * .97, Math.sin(a) * r), c: V(0, dno + y * (1 - dno) - .1, 0) }; };
function zdzbla(n, sz, luk, y0 = 1) {                  // kępa trawy: wąskie wygięte liście
  const P = [], N = [], T = [], I = [];
  for (let i = 0; i < n; i++) {
    const a = los() * 6.283, l = y0 * (.6 + .4 * los()), w = luk * (.35 + .65 * los()), dx = Math.cos(a), dz = Math.sin(a), o = P.length / 3, r0 = los() * .08;
    for (const [t, s] of [[0, 1], [.5, .8], [1, 0]]) {
      const r = r0 + w * .5 * t * t, y = l * (t - .28 * t * t * luk) / (1 - .28 * luk), q = sz * s / 2;
      P.push(dx * r - dz * q, y, dz * r + dx * q, dx * r + dz * q, y, dz * r - dx * q);
      N.push(dx * .5, 1, dz * .5, dx * .5, 1, dz * .5); T.push(0, t, 1, t);
    }
    I.push(o, o + 1, o + 3, o, o + 3, o + 2, o + 2, o + 3, o + 5);
  }
  return geo(P, N, T, I);
}
function pret(a, b, r0, r1, n = 6) {
  const d = b.clone().sub(a), g = new THREE.CylinderGeometry(r1, r0, d.length(), n, 1, true);
  g.translate(0, d.length() / 2, 0); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize())); g.translate(a.x, a.y, a.z);
  return g;
}
function klosy(n, h0, h1, rr, sz) { const G = []; for (let i = 0; i < n; i++) { const a = los() * 6.283, r = Math.sqrt(los()) * .5; const k = V(Math.cos(a) * r, h0 + (h1 - h0) * (.6 + .4 * los()), Math.sin(a) * r), d = V(k.x * .9, h0 * .9, k.z * .9); G.push(pret(d, k, sz, sz * .3, 4)); } return mergeGeometries(G); }
function kwiaty(n, sz, dno) { const G = []; for (let i = 0; i < n; i++) { const g = new THREE.IcosahedronGeometry(sz * (.75 + los() * .5), 1); const a = los() * 6.283, u = .05 + los() * .95, s = Math.sqrt(1 - u * u); g.scale(1, .8, 1); g.translate(Math.cos(a) * s * .46, dno + u * (1 - dno) * .93, Math.sin(a) * s * .46); G.push(g); } return mergeGeometries(G); }

export function rosliny(og, lato = true) {
  const grupa = new THREE.Group(), lista = [];
  const m = (par) => podepnij(new THREE.MeshStandardMaterial({ roughness: .85, side: THREE.DoubleSide, ...par }));
  const mL = (kol, typ) => m({ map: lisc(kol, typ), alphaTest: .45 });
  const G = {
    drzewo(dno, n, bok, f) { return karty(n, bok, f(dno)); },
  };
  const pien = (gr, wys, gal) => { const L = [pret(V(0, -.02, 0), V(0, wys, 0), gr, gr * .35, 8)]; for (let i = 0; i < gal; i++) { const a = i * 2.4, y = .3 + .55 * i / gal; L.push(pret(V(0, y, 0), V(Math.cos(a) * .32 * (1.1 - y * .7), y + .16, Math.sin(a) * .32 * (1.1 - y * .7)), gr * .35, gr * .08, 5)); } return mergeGeometries(L); };
  const spec = {
    D1: [[G.drzewo(.28, 950, .13, jajo), mL([128, 160, 84], 'drobne')], [pien(.012, .95, 14), m({ color: '#e9e6df' })]],
    D3: [[G.drzewo(.1, 620, .24, jajo), mL([88, 128, 62], 'lisc')], [pien(.018, .85, 6), m({ color: '#7c7468' })]],
    D4: [[G.drzewo(.1, 420, .24, jajo), mL([112, 146, 84], 'lisc')], [pien(.018, .85, 6), m({ color: '#75695c' })]],
    K3: [[karty(170, .36, kula(0)), mL([62, 96, 60], 'igly')]],
    K4: [[karty(150, .38, kula(0)), mL([68, 104, 66], 'igly')]],
    KR1: [[karty(170, .3, kula(.06)), mL([96, 130, 66], 'lisc')], [kwiaty(26, .085, .3), m({ color: '#dfe6c2' })]],
    KR2: [[karty(170, .3, kula(.04)), mL([92, 128, 68], 'lisc')], [kwiaty(24, .1, .3), m({ color: '#f1f1e8' })]],
    KR3: [[karty(170, .26, kula(.04)), mL([98, 132, 74], 'drobne')], [kwiaty(18, .05, .4), m({ color: '#b99bc6' })]],
    KR4: [[karty(150, .22, kula(.55)), mL([98, 132, 74], 'drobne')], [pien(.02, .6, 0), m({ color: '#75695c' })]],
    O1: [[karty(120, .3, kula(.05)), mL([100, 134, 82], 'lisc')], [kwiaty(26, .022, .2), m({ color: '#46598c' })]],
    O3: [[karty(26, .55, kula(0)), mL([84, 132, 58], 'lisc')], [kwiaty(6, .07, .1), m({ color: '#c8362e' })]],
    H1: [[karty(40, .45, kula(0)), mL([128, 146, 100], 'drobne')]],
    B1: [[karty(46, .42, kula(0)), mL([122, 142, 112], 'drobne')], [klosy(34, .5, 1.05, .5, .016), m({ color: '#8f88c4' })]],
    B2: [[karty(34, .45, () => { const a = kula(0)(); a.p.y *= .5; return a; }), mL([96, 124, 78], 'drobne')], [klosy(22, .4, 1.05, .5, .018), m({ color: '#6a4fa3' })]],
    L1: [[zdzbla(46, .035, .9, .7), m({ color: '#93a08a' })], [klosy(34, .7, 1.05, .5, .022), m({ color: '#7d6bb8' })]],
    T2: [[zdzbla(120, .016, 1), m({ color: '#93a862' })], [klosy(14, .85, 1.12, .4, .018), m({ color: '#d9cba8' })]],
    T5: [[zdzbla(80, .02, 1, .7), m({ color: '#7f9a54' })], [klosy(16, .72, 1.1, .5, .02), m({ color: '#d2bf7e' })]],
    T6: [[zdzbla(80, .03, 1.1), m({ color: '#a4bb62' })]],
    T7: [[zdzbla(110, .016, 1.15), m({ color: '#a3b06a' })], [klosy(8, .8, 1.1, .4, .012), m({ color: '#cdb98a' })]],
  };
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  for (const [k, poz] of Object.entries(og.rosliny)) {
    if (!poz.length || !spec[k]) continue;
    const zm = poz.map(() => [los() * 6.283, .88 + los() * .24]);
    for (const [g, mat] of spec[k]) {
      const i = new THREE.InstancedMesh(g, mat, poz.length);
      i.castShadow = true; i.receiveShadow = true; i.userData = { gat: k, poz, zm, info: `${og.gat[k].pl}` };
      grupa.add(i); lista.push(i);
    }
  }
  // żywopłot: gęste karty wzdłuż osi, jądro nieprzezroczyste
  const h = og.zywoplot, zy = new THREE.Group(), odc = [];
  let dl = 0; for (let i = 1; i < h.length; i++) { const l = Math.hypot(h[i][0] - h[i - 1][0], h[i][1] - h[i - 1][1]); odc.push([dl, l, h[i - 1], h[i]]); dl += l; }
  const nk = Math.round(dl * 230), pz = [];
  for (let i = 0; i < nk; i++) {
    const s = los() * dl, o = odc.find(q => s <= q[0] + q[1]) ?? odc.at(-1), t = (s - o[0]) / o[1], sc = los(), a = los();
    const [u, y, n] = sc < .4 ? [-.5, a, [-1, .2]] : sc < .8 ? [.5, a, [1, .2]] : [a - .5, 1, [0, 1]];
    const dx = (o[3][0] - o[2][0]) / o[1], dy = (o[3][1] - o[2][1]) / o[1];
    pz.push({ x: o[2][0] + (o[3][0] - o[2][0]) * t, z: -(o[2][1] + (o[3][1] - o[2][1]) * t), px: -dy, pz: -dx, u, y, n: [n[0] * -dy, n[1], n[0] * -dx], r: [los() - .5, los() * 6.3, los() - .5] });
  }
  const mZ = mL([64, 98, 58], 'igly'), mJ = m({ color: '#2f4a2c' });
  function plotZ(H, W) {
    zy.children.forEach(c => c.geometry.dispose()); zy.clear();
    let i = 0;
    const g = karty(nk, .34, () => { const q = pz[i++]; return { p: V(q.x + q.px * q.u * W, -.05 + q.y * H, q.z + q.pz * q.u * W), c: V(q.x + q.px * q.u * W - q.n[0], -.05 + q.y * H - q.n[1], q.z + q.pz * q.u * W - q.n[2]) }; });
    const a = new THREE.Mesh(g, mZ); a.castShadow = a.receiveShadow = true;
    a.userData = { info: `${og.gat.Z1.pl}, ${dl.toFixed(1).replace('.', ',')} m` };
    zy.add(a);
    for (const [, l, p, q] of odc) { const b = new THREE.Mesh(new THREE.BoxGeometry(l + W * .6, H * .97, W * .82), mJ); b.position.set((p[0] + q[0]) / 2, H * .97 / 2 - .08, -(p[1] + q[1]) / 2); b.rotation.y = Math.atan2(q[1] - p[1], q[0] - p[0]); b.castShadow = true; b.userData = a.userData; zy.add(b); }
  }
  grupa.add(zy);
  // warzywa w skrzyniach i szklarni
  const w = [];
  const gr = (b, y, hh, co) => { for (let x = b[0] + .15; x < b[2] - .1; x += .24) for (let z = b[1] + .15; z < b[3] - .1; z += .24) w.push([x + los() * .06, z + los() * .06, y, hh * (.7 + los() * .6), co]); };
  og.warzywa.forEach(b => gr(b, .62, .26, 0));
  const s = og.szklarnia, sy = (s[1] + s[3]) / 2; gr([s[0] + .3, s[1] + .15, s[2] - .2, s[1] + .65], .22, 1.0, 1); gr([s[0] + .3, s[3] - .65, s[2] - .2, s[3] - .15], .22, 1.0, 1);
  const iw = new THREE.InstancedMesh(karty(26, .5, kula(0)), mL([104, 152, 66], 'lisc'), w.length);
  w.forEach(([x, y, z, hh, t], i) => iw.setMatrixAt(i, M.compose(V(x, z, -y), Q.setFromEuler(E.set(0, los() * 6, 0)), V(t ? .34 : .28, hh, t ? .34 : .28))));
  iw.castShadow = true; iw.userData.info = 'Warzywnik: rośliny poglądowe'; grupa.add(iw);
  return {
    grupa,
    wiek(rok) {
      for (const i of lista) {
        const { gat, poz, zm } = i.userData, [H, S] = og.gat[gat].wzrost[rok];
        poz.forEach((p, j) => { const k = zm[j][1]; i.setMatrixAt(j, M.compose(V(p[0], p[2] - .02, -p[1]), Q.setFromEuler(E.set(0, zm[j][0], 0)), V(S * k, H * k, S * k))); });
        i.instanceMatrix.needsUpdate = true; i.computeBoundingSphere();
      }
      plotZ(...og.gat.Z1.wzrost[rok]);
    },
  };
}
