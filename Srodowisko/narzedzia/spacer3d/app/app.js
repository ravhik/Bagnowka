// Spacer 3D po domu Bagnówka. Układ sceny: x na wschód, y w górę od ±0,00, z na południe (−y projektu), metry.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { PointerLockControls } from 'three/addons/controls/PointerLockControls.js';
import { MeshoptDecoder } from 'meshoptimizer';
import { opisMaterialu } from './tekstury.js';
import { podepnij, niebo, postproces, slonce, U, MAKS } from './swiatlo.js';
import { rosliny } from './rosliny.js';

const $ = s => document.querySelector(s), el = (t, c, h) => { const e = document.createElement(t); if (c) e.className = c; if (h != null) e.innerHTML = h; return e; };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const bez = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const postep = (t, p) => { $('#ladT').textContent = t; $('#ladP').style.transform = `scaleX(${p})`; return new Promise(r => setTimeout(r, 0)); };
const dotyk = matchMedia('(pointer: coarse)').matches;
const EYE = 1.7, ZP = 3.23;

const GRUPY = {
  el: ['Elektryka 230 V', '#ffc400', 'gniazda, światło, rozdzielnice, trasy'],
  sh: ['Smart Home i teletechnika', '#b978ff', '24 V, czujniki, LAN, alarm'],
  wod: ['Woda zimna i ciepła', '#3f86ff', 'zimna, ciepła, cyrkulacja'],
  kan: ['Kanalizacja', '#e08024', 'pion KS1, podejścia, przykanalik'],
  co: ['Ogrzewanie podłogowe', '#ff3d6e', 'pętle, rozdzielacze CO01–CO03'],
  went: ['Wentylacja mechaniczna', '#35d484', 'nawiew, wywiew, czerpnia, wyrzutnia'],
  klim: ['Klimatyzacja', '#19d3d9', 'czynnik i skropliny'],
  pc: ['Pompa ciepła, dolne źródło', '#12b99a', 'solanka i sondy gruntowe'],
  deszcz: ['Deszczówka i drenaż RZ', '#4fb6d6', 'rury spustowe, zbiornik ZD, rozsączanie'],
  naw: ['Nawadnianie ogrodu', '#9be15d', '6 sekcji, zraszacze, linia wody'],
  elogr: ['Elektryka ogrodu', '#ffd95e', 'kable, słupki, oprawy'],
};
const KOL = {
  230: '#ffc400', selv: '#b978ff', zw: '#2f7bff', cwu: '#ff3b30', cyr: '#ff9a76', kan: '#e08024', zas: '#ff2e55', pow: '#4cb8ff', naw: '#35d484', wyw: '#f0b04a', czerp: '#8be8d0', wyrz: '#b98a5a', okap: '#c7c05a', kominek: '#9aa0a6',
  czynnik: '#19d3d9', skropliny: '#7f9bd1', solanka: '#12b99a', sonda: '#0f9f86', deszcz: '#4fb6d6', woda: '#2f7bff', S1: '#9be15d', S2: '#5fd38a', S3: '#c9e265', S4: '#e8d44d', S5: '#6fc3e8', S6: '#f29e6d',
};
const LEG = { wod: [['zw', 'zimna'], ['cwu', 'ciepła'], ['cyr', 'cyrkulacja']], co: [['zas', 'zasilanie'], ['pow', 'powrót']], went: [['naw', 'nawiew'], ['wyw', 'wywiew'], ['czerp', 'czerpnia'], ['wyrz', 'wyrzutnia'], ['okap', 'okap']], klim: [['czynnik', 'czynnik'], ['skropliny', 'skropliny']], naw: ['S1', 'S2', 'S3', 'S4', 'S5', 'S6'].map(s => [s, s]) };

const stan = { tryb: 'orbit', czas: 13, xray: 1, teren: 1, meble: true, ros: true, kond: 'all', wiek: '10', lampy: 'auto', ao: true, inst: Object.fromEntries(Object.keys(GRUPY).map(k => [k, false])), etyk: true };

async function dane(id, tekst) {
  const e = document.getElementById(id), s = atob(e.textContent.trim()); e.remove();
  const b = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
  const r = new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip')));
  return tekst ? r.json() : new Uint8Array(await r.arrayBuffer());
}

let renderer, scene, cam, orbit, lock, nieb, post, ROS, D, H = null, brudne = true;
const mats = new Map(), partie = [], drzwi = [], inst = {}, swiatla = [], klik = [], emis = [];

function materialW(m, w) {
  const k = m + '|' + w;
  if (!mats.has(k)) {
    const o = opisMaterialu(m), mt = podepnij(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, ...o.par }));
    mt.userData = { baza: mt.opacity, szklo: o.szklo, kafel: o.kafel, w };
    if (o.lampa) { mt.emissive = new THREE.Color('#ffdca8'); mt.emissiveIntensity = 0; emis.push([mt, 3.2]); }
    mats.set(k, mt);
  }
  return mats.get(k);
}

// Siatka z indeksów: krawędzie ostrzejsze niż 38° łamane, UV w metrach wg dominującej osi normalnej
function geometria(P, I, kaf, prze) {
  const nt = I.length / 3, fn = new Float32Array(nt * 3), nv = P.length / 3, ile = new Uint32Array(nv + 1);
  for (let t = 0; t < nt; t++) {
    const a = I[t * 3] * 3, b = I[t * 3 + 1] * 3, c = I[t * 3 + 2] * 3;
    const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
    fn[t * 3] = uy * vz - uz * vy; fn[t * 3 + 1] = uz * vx - ux * vz; fn[t * 3 + 2] = ux * vy - uy * vx;
    for (let j = 0; j < 3; j++) ile[I[t * 3 + j] + 1]++;
  }
  for (let i = 0; i < nv; i++) ile[i + 1] += ile[i];
  const poz = ile.slice(), adj = new Uint32Array(I.length);
  for (let i = 0; i < I.length; i++) adj[poz[I[i]]++] = (i / 3) | 0;
  const op = new Float32Array(I.length * 3), on = new Int8Array(I.length * 4), ou = new Float32Array(I.length * 2);
  for (let t = 0; t < nt; t++) {
    const x = fn[t * 3], y = fn[t * 3 + 1], z = fn[t * 3 + 2], l = Math.hypot(x, y, z) || 1, ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z);
    for (let j = 0; j < 3; j++) {
      const q = t * 3 + j, v = I[q];
      let sx = 0, sy = 0, sz = 0;
      for (let k = ile[v]; k < ile[v + 1]; k++) { const o = adj[k] * 3, m = Math.hypot(fn[o], fn[o + 1], fn[o + 2]) || 1; if ((fn[o] * x + fn[o + 1] * y + fn[o + 2] * z) / (m * l) > .788) { sx += fn[o]; sy += fn[o + 1]; sz += fn[o + 2]; } }
      const s = 127 / (Math.hypot(sx, sy, sz) || 1);
      on[q * 4] = sx * s; on[q * 4 + 1] = sy * s; on[q * 4 + 2] = sz * s;
      const X = op[q * 3] = P[v * 3], Y = op[q * 3 + 1] = P[v * 3 + 1], Z = op[q * 3 + 2] = P[v * 3 + 2];
      if (kaf) { const [a, b] = ay >= ax && ay >= az ? [X, Z] : ax > az ? [Z, Y] : [X, Y]; ou[q * 2] = a / kaf[0]; ou[q * 2 + 1] = b / kaf[1]; }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(op, 3)); g.setAttribute('normal', new THREE.BufferAttribute(on, 4, true));
  if (kaf) g.setAttribute('uv', new THREE.BufferAttribute(ou, 2));
  if (prze) g.translate(...prze);
  return g;
}

function bryly(bin) {
  const zaw = new Map();
  for (const p of D.opis) {
    const v = new Uint8Array(p.n * 8), f = new Uint8Array(p.i * 4);
    MeshoptDecoder.decodeVertexBuffer(v, p.n, 8, bin.subarray(p.v[0], p.v[0] + p.v[1]));
    MeshoptDecoder.decodeIndexBuffer(f, p.i, 4, bin.subarray(p.f[0], p.f[0] + p.f[1]));
    const s = new Int16Array(v.buffer), u = p.s / 1000, P = new Float32Array(p.n * 3);
    for (let i = 0; i < p.n; i++) { P[i * 3] = s[i * 4] * u; P[i * 3 + 1] = s[i * 4 + 2] * u; P[i * 3 + 2] = -s[i * 4 + 1] * u; }
    const mt = materialW(p.m, p.w);
    let o = null;
    if (p.dyn) o = p.dyn.t === 'obrot' ? [-p.dyn.o[0], 0, p.dyn.o[1]] : p.dyn.t === 'brama' ? [0, -p.dyn.z, 0] : [0, 0, 0];
    const me = new THREE.Mesh(geometria(P, new Uint32Array(f.buffer), mt.userData.kafel, o), mt);
    me.castShadow = !mt.userData.szklo && p.w !== 'podlogi' && !['laka'].includes(p.m); me.receiveShadow = true;
    me.userData = { w: p.w, k: p.k, el: p.el };
    if (p.dyn) {
      const nazwa = D.elementy[p.el[0][0]][0], kl = nazwa + p.k;
      if (!zaw.has(kl)) {
        const g = new THREE.Group(); g.userData = { k: p.k };
        if (o[0] || o[2]) g.position.set(-o[0], 0, -o[2]); else if (p.dyn.t === 'brama') g.position.y = p.dyn.z;
        scene.add(g);
        const d = { ...p.dyn, g, k: p.k, a: 0, cel: 0, nazwa, poz0: g.position.clone() };
        if (d.t === 'obrot') d.r = [d.c[0] - d.o[0], d.c[1] - d.o[1]];
        zaw.set(kl, d); drzwi.push(d);
      }
      zaw.get(kl).g.add(me);
    } else scene.add(me);
    partie.push(me); klik.push(me);
  }
}

// Rury i kanały: łamana wyciągnięta profilem okrągłym lub prostokątnym, z uciosem na załamaniach
function wyciagnij(tr) {
  const P = [], N = [], I = [], zak = [];
  for (const r of tr) {
    const p = r.p.map(q => V3(q[0], q[2], -q[1])).filter((q, i, a) => !i || q.distanceToSquared(a[i - 1]) > 1e-7), n = p.length;
    if (n < 2) continue;
    zak.push([r.id, I.length / 3]);
    const pr = Array.isArray(r.d), R = pr ? 0 : r.d / 2, ns = pr ? 4 : r.d > .06 ? 12 : r.d > .02 ? 7 : 5;
    let up = null;
    const T = []; for (let i = 0; i < n - 1; i++) T.push(p[i + 1].clone().sub(p[i]).normalize());
    let bok = null, o0 = P.length / 3;
    for (let i = 0; i < n; i++) {
      const a = T[Math.max(0, i - 1)], b = T[Math.min(n - 2, i)], t = a.clone().add(b); if (t.lengthSq() < 1e-4) t.copy(b); t.normalize();
      const c = Math.max(.35, a.dot(t));
      if (!bok) bok = Math.abs(b.y) > .9 ? V3(1, 0, 0) : V3(0, 1, 0).cross(b).normalize();
      else if (Math.abs(b.y) < .9) bok = V3(0, 1, 0).cross(t).normalize();
      bok.addScaledVector(t, -bok.dot(t)).normalize();
      up = t.clone().cross(bok).normalize();
      const zg = b.clone().sub(a).normalize(), zb = zg.lengthSq() > .5 ? Math.abs(zg.dot(bok)) : 0, zu = zg.lengthSq() > .5 ? Math.abs(zg.dot(up)) : 0;
      const kb = 1 + (1 / c - 1) * zb, ku = 1 + (1 / c - 1) * zu;
      for (let j = 0; j < ns; j++) {
        let x, y; if (pr) { x = (j === 0 || j === 3 ? .5 : -.5) * r.d[0]; y = (j < 2 ? .5 : -.5) * r.d[1]; } else { const f = j / ns * 6.2832; x = Math.cos(f) * R; y = Math.sin(f) * R; }
        const q = p[i].clone().addScaledVector(bok, x * kb).addScaledVector(up, y * ku), nn = bok.clone().multiplyScalar(x).addScaledVector(up, y).normalize();
        P.push(q.x, q.y, q.z); N.push(nn.x, nn.y, nn.z);
      }
    }
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < ns; j++) { const a = o0 + i * ns + j, b = o0 + i * ns + (j + 1) % ns; I.push(a, b, b + ns, a, b + ns, a + ns); }
    for (let j = 1; j < ns - 1; j++) { I.push(o0, o0 + j + 1, o0 + j); const e = o0 + (n - 1) * ns; I.push(e, e + j, e + j + 1); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I);
  return [g, zak];
}
const matInst = [];
const matI = (k, em = .32) => { const m = podepnij(new THREE.MeshStandardMaterial({ color: k, emissive: k, emissiveIntensity: em, roughness: .5, side: THREE.DoubleSide })); matInst.push(m); return m; };

function instalacje() {
  for (const k of Object.keys(GRUPY)) { inst[k] = new THREE.Group(); inst[k].name = k; inst[k].visible = false; scene.add(inst[k]); }
  const po = new Map();
  D.rury.forEach((r, i) => { r.id = i; const k = [r.w, r.t, r.k ?? 9].join('|'); if (!po.has(k)) po.set(k, []); po.get(k).push(r); });
  for (const [k, L] of po) {
    const [w, t, kd] = k.split('|'), [g, zak] = wyciagnij(L), m = new THREE.Mesh(g, matI(KOL[t]));
    m.userData = { rury: zak, w, k: +kd }; inst[w].add(m); klik.push(m);
  }
  for (const m of partie) if (inst[m.userData.w]) inst[m.userData.w].add(m);
  setTimeout(() => Object.values(inst).forEach(g => g.traverse(o => { o.renderOrder = 5; })), 0);
  // punkty: puszki i osprzęt jako znaczniki
  const ks = new THREE.BoxGeometry(.085, .085, .085), kula = new THREE.SphereGeometry(.055, 12, 8), M = new THREE.Matrix4();
  for (const kd of [0, 1]) for (const [w, f, g, kol] of [['el', p => p.g === 'G', ks, '#ffb000'], ['el', p => p.g === 'L' || p.g === 'LED', kula, '#ffe680'], ['sh', p => 'TKH'.includes(p.g) && p.g !== 'LED', ks, '#b978ff']]) {
    const L = D.punkty.filter(p => p.k === kd && f(p)), i = new THREE.InstancedMesh(g, matI(kol, .5), L.length);
    L.forEach((p, j) => i.setMatrixAt(j, M.makeTranslation(p.x, p.z, -p.y)));
    i.userData = { punkty: L, w, k: kd }; inst[w].add(i); klik.push(i);
  }
  const O = D.ogrod, G2 = [...O.punkty, ...O.oprawy], io = new THREE.InstancedMesh(ks, matI('#ffd95e', .5), G2.length);
  G2.forEach((p, j) => io.setMatrixAt(j, M.makeTranslation(p.x, p.z, -p.y))); io.userData = { punkty: G2, w: 'elogr', k: 9 }; inst.elogr.add(io); klik.push(io);
  for (const l of O.linie) for (const q of l.p) { const [g] = wyciagnij([{ id: 0, d: .03, p: q.map(a => [...a, l.z]) }]); const m = new THREE.Mesh(g, matI('#ffe9a0', .6)); m.userData = { info: `${l.id} ${l.n}`, w: 'elogr', k: 9 }; inst.elogr.add(m); klik.push(m); }
  for (const z of O.zraszacze) {
    const g = new THREE.Group(), a0 = (z.a - z.l / 2) * Math.PI / 180;
    const wyc = new THREE.Mesh(new THREE.CircleGeometry(z.r, 40, a0, z.l * Math.PI / 180), new THREE.MeshBasicMaterial({ color: KOL[z.s], transparent: true, opacity: .16, side: THREE.DoubleSide, depthWrite: false }));
    wyc.rotation.x = -Math.PI / 2; wyc.position.y = .05 + z.s[1] * .004;
    const h = new THREE.Mesh(new THREE.CylinderGeometry(.045, .045, .16, 12), matI(KOL[z.s], .5)); h.userData = { info: z.n + `, sekcja ${z.s}`, w: 'naw', k: 9 }; klik.push(h);
    g.position.set(z.x, 0, -z.y); g.add(wyc, h); inst.naw.add(g);
  }
}

// ---------------------------------------------------------------- światła domu i ogrodu
function lampy() {
  for (const p of D.pokoje) {
    const L = D.punkty.filter(q => q.p === p.id && (q.g === 'L' || q.g === 'LED') && q.x > p.b[0] - .3 && q.x < p.b[2] + .3), n = Math.min(4, Math.max(1, Math.round(p.a / 9)));
    const A = L.length ? L : [{ x: (p.b[0] + p.b[2]) / 2, y: (p.b[1] + p.b[3]) / 2, z: p.z[0] + 2.4 }];
    let C = Array.from({ length: Math.min(n, A.length) }, (_, i) => ({ ...A[Math.floor(i * A.length / Math.min(n, A.length))] }));
    for (let it = 0; it < 8; it++) { const s = C.map(() => [0, 0, 0, 0]); for (const q of A) { let b = 0, bd = 1e9; C.forEach((c, i) => { const d = (c.x - q.x) ** 2 + (c.y - q.y) ** 2; if (d < bd) { bd = d; b = i; } }); const t = s[b]; t[0] += q.x; t[1] += q.y; t[2] += q.z; t[3]++; } C = C.map((c, i) => s[i][3] ? { x: s[i][0] / s[i][3], y: s[i][1] / s[i][3], z: s[i][2] / s[i][3] } : c); }
    const moc = (3.1 * Math.sqrt(p.a) / C.length + 1);
    for (const c of C) swiatla.push({ p: V3(clamp(c.x, p.b[0] + .35, p.b[2] - .35), Math.min(Math.max(c.z, p.z[0] + 1.9), p.z[1] - .35), -clamp(c.y, p.b[1] + .35, p.b[3] - .35)), c: [1, .80, .56], m: moc, a: .05, b: [V3(p.b[0] - .12, p.z[0] - .1, -p.b[3] - .12), V3(p.b[2] + .12, p.z[1] + .4, -p.b[1] + .12)], dom: 1, k: +(p.id[0] === '2') });
  }
  const O = D.ogrod, B = [V3(-60, -1, -40), V3(80, 12, 60)];
  const dod = (x, y, z, m, c = [1, .74, .46], b = B) => swiatla.push({ p: V3(x, z, -y), c, m, a: 0, b });
  const ELEW = [V3(-60, -1, -40), V3(80, 3.3, 60)];
  for (const q of O.oprawy) dod(q.x + (q.g === 'EL' || q.g === 'ELW' ? (q.x > 18 ? .3 : 0) : 0), q.y - ((q.g === 'EL' || q.g === 'ELW') && q.x < 18 ? .3 : 0), q.g[0] === 'O' && 'OG2 OG3'.includes(q.g) ? .35 : q.z, Math.min(5, .5 + q.lm / 160), undefined, ELEW);
  for (const l of O.linie) for (const q of l.p) { const n = Math.max(1, Math.round(Math.hypot(q.at(-1)[0] - q[0][0], q.at(-1)[1] - q[0][1]) / 3)); for (let i = 0; i < Math.min(3, n); i++) { const t = (i + .5) / Math.min(3, n), a = q[0], b = q.at(-1); dod(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, l.z - .1, 2.2, undefined, ELEW); } }
  // widoczne punkty świetlne w ogrodzie
  const M = new THREE.Matrix4(), g = new THREE.SphereGeometry(.035, 10, 8), mt = new THREE.MeshStandardMaterial({ color: '#fff0d0', emissive: '#ffca80', emissiveIntensity: 0 }); emis.push([mt, 5]);
  const i = new THREE.InstancedMesh(g, mt, O.oprawy.length); O.oprawy.forEach((q, j) => i.setMatrixAt(j, M.makeTranslation(q.x, q.g[0] === 'O' && q.z < .2 ? .03 : q.z - .06, -q.y))); scene.add(i);
  for (const l of O.linie) for (const q of l.p) { const [gg] = wyciagnij([{ id: 0, d: .012, p: q.map(a => [...a, l.z]) }]); scene.add(new THREE.Mesh(gg, mt)); }
}
let ciemno = 0;
function wybierzLampy() {
  const on = stan.lampy === 'wl' ? 1 : stan.lampy === 'wyl' ? 0 : ciemno;
  if (on < .02) { U.uN.value = 0; return; }
  const c = stan.tryb === 'spacer' ? cam.position : orbit.target.clone().lerp(cam.position, .25), k = H?.k ?? 0;
  const L = swiatla.filter(s => widK(s.dom ? (s.k ? 1 : 0) : 9)).map(s => [s.p.distanceTo(c) + (stan.tryb === 'spacer' && s.dom && s.k !== k ? 8 : 0), s]).sort((a, b) => a[0] - b[0]).slice(0, MAKS);
  U.uN.value = L.length;
  L.forEach(([, s], i) => { U.uLP.value[i].set(s.p.x, s.p.y, s.p.z, s.a); U.uLC.value[i].set(...s.c).multiplyScalar(s.m * on); U.uB0.value[i].copy(s.b[0]); U.uB1.value[i].copy(s.b[1]); });
}

// ---------------------------------------------------------------- widoczność
const widK = k => k === 9 || stan.kond === 'all' || (stan.kond === 'dach' ? k < 2 : k < 1);
function widocznosc() {
  const XR = new Set(['sciany', 'stropy', 'dach', 'podlogi', 'konstrukcja', 'stolarka']);
  for (const m of partie) {
    const u = m.userData, mb = u.w === 'wyposazenie' ? stan.meble : true;
    m.visible = (u.w in inst ? true : widK(u.k)) && mb && (XR.has(u.w) ? stan.xray > .02 : u.w === 'ogrod' ? stan.teren > .02 : true);
  }
  for (const m of mats.values()) {
    const u = m.userData, a = XR.has(u.w) ? stan.xray : u.w === 'ogrod' ? stan.teren : 1, o = u.baza * (u.szklo ? Math.max(.3, a) : a < .6 ? a * a * 1.2 + a * .28 : a), t = u.szklo || a < .995;
    if (m.transparent !== !!t) m.needsUpdate = true;
    m.transparent = !!t; m.opacity = o; m.depthWrite = !t;
  }
  const nad = stan.xray < .6 || stan.teren < .6;                 // w X-Ray instalacje rysowane po duchach ścian, żeby nie bladły
  for (const m of matInst) { if (m.transparent !== nad) m.needsUpdate = true; m.transparent = nad; }
  for (const [k, g] of Object.entries(inst)) { g.visible = stan.inst[k]; for (const c of g.children) if (c.userData.k != null) c.visible = widK(c.userData.k); }
  ROS.grupa.visible = stan.ros;
  nieb.sun.shadow.needsUpdate = true; brudne = true;
}
function ustawCzas() {
  const s = nieb.ustaw(stan.czas); ciemno = clamp(1 - s.dz * 1.25, 0, 1);
  const on = stan.lampy === 'wl' ? 1 : stan.lampy === 'wyl' ? 0 : ciemno;
  for (const [m, i] of emis) m.emissiveIntensity = i * on;
  U.uWn.value.copy(U.uWn0.value).add(V3(.20, .145, .09).multiplyScalar(on * (stan.tryb === 'orbit' ? 1.6 : .55)));
  renderer.toneMappingExposure = 1.0 + s.noc * .3;
  const g = Math.floor(stan.czas), mi = Math.round((stan.czas - g) * 60);
  $('#czasT').textContent = `${String(g + (mi === 60)).padStart(2, '0')}:${String(mi % 60).padStart(2, '0')}`;
  document.querySelectorAll('[data-pora]').forEach(b => b.setAttribute('aria-pressed', Math.abs(+b.dataset.pora - stan.czas) < .3));
}

// ---------------------------------------------------------------- spacer
const klaw = new Set(), joy = { x: 0, y: 0 }, pred = V3(0, 0, 0);
const wys = (k, x, y) => { const g = D.chod, i = Math.floor((x - g.x0) / g.s), j = Math.floor((y - g.y0) / g.s); if (i < 0 || j < 0 || i >= g.nx || j >= g.ny) return null; const v = D.H[(k * g.ny + j) * g.nx + i]; return v < -30000 ? null : v / 1000; };
function pole(x, y, h) { let b = null; for (const k of [0, 1]) { const v = wys(k, x, y); if (v != null && Math.abs(v - h) < .36 && (!b || Math.abs(v - h) < Math.abs(b.h - h))) b = { k, h: v }; } return b; }
function krok(dx, dy) {
  const d = Math.hypot(dx, dy), n = Math.max(1, Math.ceil(d / .04));
  for (let i = 0; i < n; i++) {
    let ok = false;
    for (const [a, b] of [[dx / n, dy / n], [dx / n, 0], [0, dy / n]]) { if (!a && !b) continue; const q = pole(H.x + a, H.y + b, H.h); if (q) { H.x += a; H.y += b; H.h = q.h; H.k = q.k; ok = true; break; } }
    if (!ok) { pred.set(0, 0, 0); break; }
  }
}
function najblizsze(x, y, k) { for (let r = 0; r < 60; r++) for (let a = 0; a < Math.max(1, r * 6); a++) { const f = a / Math.max(1, r * 6) * 6.283, X = x + Math.cos(f) * r * .05, Y = y + Math.sin(f) * r * .05, h = wys(k, X, Y); if (h != null) return { x: X, y: Y, h, k }; } return null; }
let lot = null;
function idz(x, y, k, cx, cy, cz) {
  const n = najblizsze(x, y, k); if (!n) return;
  if (stan.tryb !== 'spacer') tryb('spacer', false);
  H = n; pred.set(0, 0, 0);
  cam.position.set(n.x, n.h + EYE, -n.y); cam.lookAt(cx, cz ?? n.h + EYE - .28, -cy);
  drzwi.forEach(d => { if (d.k === k) ruchDrzwi(d, 1); });
  brudne = true; wybierzLampy();
}
function ruchDrzwi(d, dt) {
  if (stan.tryb !== 'spacer') d.cel = 0;
  else {
    const o = Math.hypot(H.x - d.c[0], H.y - d.c[1]), z = Math.abs(H.h - (d.k ? ZP : 0)) < 1.2;
    const c = z && o < (d.t === 'brama' ? 3.6 : 1.55) ? 1 : z && d.cel && o < (d.t === 'brama' ? 4 : 1.8) ? 1 : 0;
    if (c && !d.cel && d.a < .02 && d.t === 'obrot') {
      const [rx, ry] = d.r; let zy;                          // kierunek, w który ma uciec skrzydło
      if (d.stale) zy = [0, /^O[57]/.test(d.nazwa) ? -1 : 1]; else zy = [d.c[0] - H.x, d.c[1] - H.y];
      d.zn = (-ry * zy[0] + rx * zy[1]) > 0 ? 1 : -1;
    }
    d.cel = c;
  }
  if (Math.abs(d.a - d.cel) < .001) return false;
  d.a = d.a < d.cel ? Math.min(d.cel, d.a + dt * 2.2) : Math.max(d.cel, d.a - dt * 1.6);
  const e = d.a * d.a * (3 - 2 * d.a);
  if (d.t === 'obrot') d.g.rotation.y = d.zn * e * 1.5;
  else if (d.t === 'brama') d.g.scale.y = 1 - e * .93;
  else { const j = Math.min(1, e * 5); d.g.position.set(d.poz0.x + d.d[0] * e, d.poz0.y, d.poz0.z - d.d[1] * j); }
  nieb.sun.shadow.needsUpdate = true;
  return true;
}

function tryb(t, ustaw = true) {
  stan.tryb = t; document.body.dataset.tryb = t;
  document.querySelectorAll('[data-tryb]').forEach(b => b.tagName === 'BUTTON' && b.setAttribute('aria-pressed', b.dataset.tryb === t));
  orbit.enabled = t === 'orbit'; lot = null; ukryjInfo();
  if (t === 'orbit') { if (lock.isLocked) lock.unlock(); cam.near = .3; cam.fov = 42; if (ustaw) kadr('caly'); if (H) drzwi.forEach(d => ruchDrzwi(d, 1)); }
  else {
    cam.near = .06; cam.fov = 68;
    if (stan.kond !== 'all') { stan.kond = 'all'; $('#kond').value = 'all'; widocznosc(); }
    if (ustaw) { if (H) { cam.position.set(H.x, H.h + EYE, -H.y); } else idz(10.7, 2.2, 0, 10.6, -4, 1.5); }
  }
  cam.updateProjectionMatrix(); ustawCzas(); brudne = true;
}
const KADRY = { caly: [[-9, 13, 29], [8.6, 1, 12]], front: [[1.5, 8, -15], [9, 1, 7]], gora: [[8.5, 34, 12.6], [8.5, 0, 12.4]], ogrod: [[24, 9, 34], [7, 0, 18]] };
function kadr(n, nat) { const [p, t] = KADRY[n], a = V3(...p), b = V3(...t); const asp = cam.aspect < 1 ? 1.55 : 1; a.sub(b).multiplyScalar(asp).add(b); if (nat || !lot && cam.position.lengthSq() < 1) { cam.position.copy(a); orbit.target.copy(b); } else lot = { p0: cam.position.clone(), t0: orbit.target.clone(), p1: a, t1: b, s: 0 }; }

// ---------------------------------------------------------------- informacje o elemencie
const ray = new THREE.Raycaster();
const WAR = { sciany: 'Ściana', stropy: 'Strop', dach: 'Dach', podlogi: 'Posadzka', stolarka: 'Stolarka', konstrukcja: 'Konstrukcja', wyposazenie: 'Wyposażenie', osprzet: 'Osprzęt', urzadzenia: 'Urządzenie', ogrod: 'Ogród' };
function wskaz(nx, ny) {
  ray.setFromCamera(new THREE.Vector2(nx, ny), cam); ray.near = cam.near;
  const trafy = ray.intersectObjects([...klik.filter(widoczny), ...(stan.ros ? ROS.grupa.children : [])], true);
  for (const t of trafy) {
    const u = t.object.userData;
    if (u.w === 'ogrod' && stan.teren < .6 || u.el && stan.xray < .6 && !['wyposazenie', 'osprzet', 'urzadzenia', 'ogrod'].includes(u.w)) continue;
    if (u.punkty) { const p = u.punkty[t.instanceId]; return info(p.id, p.n, [p.ob && `Obwód: ${p.ob}`, p.r && `Z: ${p.r}`, p.st && p.st !== '—' && p.st !== 'None' && `Sterowanie: ${p.st}`, p.kab && `Kabel: ${p.kab}${p.typ ? ' ' + p.typ : ''}`]); }
    const w = (L, i) => { let r = L[0]; for (const q of L) if (q[1] <= i) r = q; else break; return r[0]; };
    if (u.rury) { const r = D.rury[w(u.rury, t.faceIndex)], d = r.p.reduce((s, q, i) => i ? s + Math.hypot(...q.map((v, j) => v - r.p[i - 1][j])) : 0, 0); return info(GRUPY[r.w][0], r.n, [`Długość odcinka: ${d.toFixed(1).replace('.', ',')} m`]); }
    if (u.info) return info(u.w ? GRUPY[u.w]?.[0] ?? 'Ogród' : 'Roślina', u.info, []);
    if (u.el) { const e = D.elementy[w(u.el, t.faceIndex)], p = D.pokoje.find(q => q.id === e[1]); return info(WAR[e[2]] ?? GRUPY[e[2]]?.[0] ?? '', e[0], [p && `${p.id} ${p.n}`]); }
    return;
  }
  ukryjInfo();
}
const widoczny = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
function info(t, n, L) { $('#info').innerHTML = `<b>${bez(t)}</b><p>${bez(n)}</p>` + L.filter(Boolean).map(x => `<small>${bez(x)}</small>`).join(''); $('#info').hidden = false; }
const ukryjInfo = () => { $('#info').hidden = true; };

// ---------------------------------------------------------------- panel, plan, etykiety
const OGR = [['Wejście', 10.7, 1.6, 10.6, -4.6], ['Podjazd', 5.4, 4.6, 6, -2], ['Taras', 7.6, -17.6, 3, -14.6], ['Tarasik przy salonie', 12.4, -19.2, 12.6, -17], ['Jacuzzi', 2.2, -18.6, -.1, -16.7], ['Ogród', 9, -24.5, 9, -15], ['Plac zabaw', 3.6, -24.4, .4, -27], ['Warzywnik i szklarnia', 13.2, -26.6, 18, -29]];
const SKROT = [['Salon', '1.09'], ['Kuchnia', '1.11'], ['Kotłownia i rozdzielnia', '1.14'], ['Łazienka', '1.05'], ['Taras', 'o2'], ['Ogród', 'o5'], ['Poddasze', '2.01'], ['Strych', '2.07']];
const NAZ = { '1.02': 'Hol', '1.04': 'Gabinet', '1.12': 'Garderoba przy garażu', '1.14': 'Kotłownia i rozdzielnia', '1.10': 'Jadalnia', '2.01': 'Hol poddasza', '2.03': 'Łazienka z sauną', '2.06': 'Siłownia', '2.07': 'Strych techniczny' };
function skocz(id) {
  if (id[0] === 'o') { const [, x, y, cx, cy] = OGR[+id.slice(1)]; return idz(x, y, 0, cx, cy, 1.2); }
  const p = D.pokoje.find(q => q.id === id); idz(p.start[0], p.start[1], +(id[0] === '2'), p.cel[0], p.cel[1], p.cz);
}
function przezroczyste(a, b) { stan.xray = a; stan.teren = b; $('#xr').value = a * 100; $('#tr').value = b * 100; opisy(); }
const opisy = () => { $('#xrT').textContent = Math.round(stan.xray * 100) + '%'; $('#trT').textContent = Math.round(stan.teren * 100) + '%'; $('#bim').setAttribute('aria-pressed', stan.xray < .6); };
function ui() {
  const L = $('#lista');
  for (const [k, [n, c, o]] of Object.entries(GRUPY)) {
    const e = el('label', 'war', `<input type="checkbox" data-inst="${k}"><i style="--c:${c}"></i><span>${n}<small>${LEG[k] ? LEG[k].map(([t, s]) => `<em style="--c:${KOL[t]}">${s}</em>`).join('') : o}</small></span>`);
    L.append(e); e.firstChild.onchange = ev => { stan.inst[k] = ev.target.checked; widocznosc(); };
  }
  const zazn = f => { for (const i of L.querySelectorAll('input')) { i.checked = f(i.dataset.inst); stan.inst[i.dataset.inst] = i.checked; } };
  $('#wsz').onclick = () => { const w = Object.values(stan.inst).every(Boolean); zazn(() => !w); widocznosc(); };
  $('#bim').onclick = () => {
    const na = stan.xray >= .6; przezroczyste(na ? .12 : 1, na ? .18 : 1);
    if (na && !Object.values(stan.inst).some(Boolean)) zazn(() => true);
    if (!na) zazn(() => false);
    stan.meble = !na; $('#meb').checked = stan.meble; stan.ros = !na; $('#ros').checked = stan.ros; widocznosc();
  };
  $('#xr').oninput = e => { stan.xray = e.target.value / 100; opisy(); widocznosc(); };
  $('#tr').oninput = e => { stan.teren = e.target.value / 100; opisy(); widocznosc(); };
  $('#meb').onchange = e => { stan.meble = e.target.checked; widocznosc(); };
  $('#ros').onchange = e => { stan.ros = e.target.checked; widocznosc(); };
  $('#ety').onchange = e => { stan.etyk = e.target.checked; brudne = true; };
  $('#ao').onchange = e => { stan.ao = e.target.checked; brudne = true; };
  $('#kond').onchange = e => { stan.kond = e.target.value; if (stan.kond !== 'all' && stan.tryb !== 'orbit') tryb('orbit'); widocznosc(); };
  $('#wiek').onchange = e => { stan.wiek = e.target.value; ROS.wiek(stan.wiek); nieb.sun.shadow.needsUpdate = brudne = true; };
  $('#lam').onchange = e => { stan.lampy = e.target.value; ustawCzas(); brudne = true; };
  $('#czas').oninput = e => { stan.czas = +e.target.value; ustawCzas(); brudne = true; };
  document.querySelectorAll('[data-pora]').forEach(b => b.onclick = () => { stan.czas = +b.dataset.pora; $('#czas').value = stan.czas; ustawCzas(); brudne = true; });
  document.querySelectorAll('button[data-tryb]').forEach(b => b.onclick = () => tryb(b.dataset.tryb));
  document.querySelectorAll('[data-kadr]').forEach(b => b.onclick = () => { if (stan.tryb !== 'orbit') tryb('orbit', false); kadr(b.dataset.kadr); });
  const S = $('#skroty');
  for (const [n, id] of SKROT) { const b = el('button', '', n); b.onclick = () => skocz(id); S.append(b); }
  const M = $('#miejsca'); M.append(new Option('Przejdź do…', ''));
  for (const [t, f] of [['Parter', p => p.id[0] === '1'], ['Poddasze', p => p.id[0] === '2']]) { const g = el('optgroup'); g.label = t; D.pokoje.filter(f).forEach(p => g.append(new Option(`${p.id} ${NAZ[p.id] ?? p.n}`, p.id))); M.append(g); }
  const g = el('optgroup'); g.label = 'Teren'; OGR.forEach((o, i) => g.append(new Option(o[0], 'o' + i))); M.append(g);
  M.onchange = () => { if (M.value) skocz(M.value); M.value = ''; M.blur(); };
  document.querySelectorAll('[data-zw]').forEach(b => b.onclick = () => { const p = document.getElementById(b.dataset.zw), z = p.classList.toggle('zw'); b.setAttribute('aria-expanded', !z); b.textContent = z ? 'Rozwiń' : 'Zwiń'; });
  if (innerWidth < 900) document.querySelectorAll('[data-zw]').forEach(b => b.click());
  // etykiety w widoku z lotu ptaka
  const E = $('#etyk');
  for (const p of D.pokoje) etykiety.push({ e: E.appendChild(el('button', '', NAZ[p.id] ?? p.n)), p: V3(p.cel[0], p.z[0] + 1.1, -p.cel[1]), id: p.id, pok: +(p.id[0] === '2') });
  OGR.forEach((o, i) => etykiety.push({ e: E.appendChild(el('button', 'og', o[0])), p: V3(i === 2 || i === 4 || i > 5 ? o[3] : o[1], .8, -(i === 2 || i === 4 || i > 5 ? o[4] : o[2])), id: 'o' + i }));
  etykiety.forEach(q => q.e.onclick = () => skocz(q.id));
  plan();
}
const etykiety = [];
let planT = null;
function plan() {
  const c = $('#plan'), g = c.getContext('2d'), X0 = -6, Y1 = 9, sk = 20, zo = 1.35, sr = () => stan.tryb === 'spacer' && H ? px(H.x, H.y) : px(8.9, -9);
  const px = (x, y) => [(x - X0) * sk, (Y1 - y) * sk];
  const tlo = k => { const t = document.createElement('canvas'); t.width = 30 * sk; t.height = 43 * sk; const q = t.getContext('2d'), G = D.chod;
    q.fillStyle = k ? '#1d2326' : '#27352a'; q.fillRect(0, 0, t.width, t.height);
    if (!k) { q.fillStyle = '#5a5e5c'; for (const w of D.ogrod.taras) { q.beginPath(); w.forEach(a => q.lineTo(...px(...a))); q.fill(); } }
    for (const p of D.pokoje.filter(p => +(p.id[0] === '2') === k)) { q.fillStyle = '#d9d4c8'; q.beginPath(); p.obrys.forEach(a => q.lineTo(...px(...a))); q.fill(); }
    q.fillStyle = 'rgba(40,44,46,.55)'; for (let j = 0; j < G.ny; j += 2) for (let i = 0; i < G.nx; i += 2) { const x = G.x0 + i * G.s, y = G.y0 + j * G.s; if (D.H[(k * G.ny + j) * G.nx + i] < -30000 && D.pokoje.some(p => +(p.id[0] === '2') === k && x > p.b[0] && x < p.b[2] && y > p.b[1] && y < p.b[3])) { const [a, b] = px(x, y); q.fillRect(a, b, sk * .11, sk * .11); } }
    return t; };
  planT = [tlo(0), tlo(1)];
  c.onclick = e => { const r = c.getBoundingClientRect(), [ox, oy] = sr(), x = (((e.clientX - r.left) / r.width - .5) * c.width / zo + ox) / sk + X0, y = Y1 - (((e.clientY - r.top) / r.height - .5) * c.height / zo + oy) / sk, k = stan.tryb === 'spacer' && H ? H.k : 0, p = D.pokoje.find(q => +(q.id[0] === '2') === k && x > q.b[0] && x < q.b[2] && y > q.b[1] && y < q.b[3]); const f = cam.getWorldDirection(V3(0, 0, 0)); p && k === +(p.id[0] === '2') ? idz(x, y, k, p.cel[0] + f.x * .01, p.cel[1]) : idz(x, y, 0, x + f.x, y - f.z); };
  plan.rys = () => { const k = H?.k ?? 0; if (stan.tryb !== 'spacer' || !H) return; const [sx, sy] = sr(), x = c.width / 2, y = c.height / 2; g.fillStyle = '#1d2326'; g.fillRect(0, 0, c.width, c.height); g.drawImage(planT[k], x - sx * zo, y - sy * zo, 30 * sk * zo, 43 * sk * zo); const d = cam.getWorldDirection(V3(0, 0, 0)), a = Math.atan2(d.z, d.x); g.fillStyle = 'rgba(255,176,64,.35)'; g.beginPath(); g.moveTo(x, y); g.arc(x, y, 46, a - .55, a + .55); g.fill(); g.fillStyle = '#ffb040'; g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); };
}
function gdzie() {
  const p = D.pokoje.find(q => +(q.id[0] === '2') === H.k && H.x > q.b[0] - .1 && H.x < q.b[2] + .1 && H.y > q.b[1] - .1 && H.y < q.b[3] + .1 && Math.abs(H.h - (H.k ? ZP : 0)) < .1 && wPoly(q.obrys, H.x, H.y));
  return p ? `${p.id} ${NAZ[p.id] ?? p.n}, ${String(p.a).replace('.', ',')} m²` : H.h > .1 && H.h < 3.2 ? 'Schody' : D.ogrod.taras.some(t => wPoly(t, H.x, H.y)) ? 'Taras' : H.x > 0 && H.x < 17.9 && H.y < 0 && H.y > -13.4 ? 'Dom' : 'Ogród';
}
function wPoly(P, x, y) { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; }

function wejscie() {
  const c = renderer.domElement; let d = null; const eu = new THREE.Euler(0, 0, 0, 'YXZ');
  const obrot = (dx, dy, s = .0032) => { eu.setFromQuaternion(cam.quaternion); eu.y -= dx * s; eu.x = clamp(eu.x - dy * s, -1.5, 1.5); eu.z = 0; cam.quaternion.setFromEuler(eu); brudne = true; };
  c.addEventListener('pointerdown', e => { d = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, id: e.pointerId, t: performance.now() }; if (stan.tryb === 'spacer' && !lock.isLocked) c.setPointerCapture(e.pointerId); });
  c.addEventListener('pointermove', e => { if (stan.tryb === 'spacer' && !lock.isLocked && d?.id === e.pointerId) { obrot(d.x - e.clientX, d.y - e.clientY, e.pointerType === 'touch' ? .005 : .0032); d.x = e.clientX; d.y = e.clientY; } });
  c.addEventListener('pointerup', e => { if (d && Math.hypot(e.clientX - d.x0, e.clientY - d.y0) < 6 && performance.now() - d.t < 500) { if (lock.isLocked) wskaz(0, 0); else wskaz(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); } d = null; });
  c.addEventListener('dblclick', () => { if (stan.tryb === 'spacer' && !dotyk) try { lock.lock(); } catch { /* podgląd bez blokady kursora: obrót przeciąganiem */ } });
  $('#mysz').onclick = () => { try { lock.lock(); } catch { /* j.w. */ } $('#mysz').blur(); };
  lock.addEventListener('lock', () => document.body.classList.add('lock')); lock.addEventListener('unlock', () => document.body.classList.remove('lock')); lock.addEventListener('change', () => { brudne = true; });
  addEventListener('keydown', e => { if (e.target.matches('select, input[type=range]') && !/^Key/.test(e.code)) return; if (/^(Key[WSADE]|Arrow|Shift)/.test(e.code)) { klaw.add(e.code); if (e.code.startsWith('Arrow')) e.preventDefault(); if (e.code === 'KeyE') wskaz(0, 0); } if (e.code === 'Escape') ukryjInfo(); });
  addEventListener('keyup', e => klaw.delete(e.code)); addEventListener('blur', () => klaw.clear());
  const J = $('#joy'), g = J.firstElementChild; let id = null;
  const ruch = e => { const r = J.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } joy.x = x; joy.y = y; g.style.transform = `translate(${x * R * .6}px,${y * R * .6}px)`; };
  J.onpointerdown = e => { id = e.pointerId; J.setPointerCapture(id); ruch(e); }; J.onpointermove = e => id === e.pointerId && ruch(e); J.onpointerup = J.onpointercancel = () => { id = null; joy.x = joy.y = 0; g.style.transform = ''; };
  addEventListener('resize', rozmiar);
}
let skala = 1;
function rozmiar() { const w = innerWidth, h = innerHeight; renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * skala); renderer.setSize(w, h); const r = renderer.getPixelRatio(); post.rozmiar(Math.floor(w * r), Math.floor(h * r)); cam.aspect = w / h; cam.updateProjectionMatrix(); brudne = true; }

let t0 = 0, licz = 0, suma = 0, ostG = '';
function klatka(t) {
  const dt = Math.min(.05, (t - t0) / 1000 || .016); t0 = t;
  let rusz = brudne; brudne = false;
  if (stan.tryb === 'spacer' && H) {
    const f = (klaw.has('KeyW') || klaw.has('ArrowUp') ? 1 : 0) - (klaw.has('KeyS') || klaw.has('ArrowDown') ? 1 : 0) - joy.y, b = (klaw.has('KeyD') || klaw.has('ArrowRight') ? 1 : 0) - (klaw.has('KeyA') || klaw.has('ArrowLeft') ? 1 : 0) + joy.x;
    const k = cam.getWorldDirection(V3(0, 0, 0)); k.y = 0; k.normalize(); const v = klaw.has('ShiftLeft') || klaw.has('ShiftRight') ? 3.6 : 1.9, l = Math.max(1, Math.hypot(f, b));
    const cel = V3((k.x * f - k.z * b) / l * v, 0, (k.z * f + k.x * b) / l * v);
    pred.lerp(cel, 1 - Math.exp(-dt * 11));
    if (pred.lengthSq() > 1e-4) { krok(pred.x * dt, -pred.z * dt); rusz = true; }
    const y = H.h + EYE, s = cam.position.y + (y - cam.position.y) * (1 - Math.exp(-dt * 12));
    if (Math.abs(s - cam.position.y) > 1e-4) rusz = true;
    cam.position.set(H.x, Math.abs(y - s) < 1e-3 ? y : s, -H.y);
    for (const q of drzwi) if (ruchDrzwi(q, dt)) rusz = true;
    if (rusz) { const n = gdzie(); if (n !== ostG) $('#gdzie').textContent = ostG = n; }
  } else {
    if (lot) { lot.s = Math.min(1, lot.s + dt * .9); const e = lot.s * lot.s * (3 - 2 * lot.s); cam.position.lerpVectors(lot.p0, lot.p1, e); orbit.target.lerpVectors(lot.t0, lot.t1, e); if (lot.s === 1) lot = null; rusz = true; }
    if (orbit.update()) rusz = true;
  }
  if (!rusz) { licz = 0; suma = 0; return; }
  wybierzLampy();
  post.rysuj(scene, cam, stan.ao && stan.xray > .6 ? .9 : 0);
  plan.rys(); rysEtyk();
  suma += dt; if (++licz === 60) { const s = suma / 60; if (s > 1 / 24 && skala > .55) { skala *= .8; rozmiar(); } else if (s < 1 / 52 && skala < 1) { skala = Math.min(1, skala * 1.12); rozmiar(); } licz = suma = 0; }
}
const vE = V3(0, 0, 0), bryla = [new THREE.Box3(V3(0, -.2, .2), V3(17.8, 3.4, 13.2)), new THREE.Box3(V3(9, -.2, 13.2), V3(17.8, 5, 17.4)), new THREE.Box3(V3(2.6, 3.4, 4.5), V3(17.6, 6, 12.5))], prom = new THREE.Ray(), vT = V3(0, 0, 0);
function zaDomem(p) { prom.origin.copy(cam.position); prom.direction.copy(p).sub(cam.position); const l = prom.direction.length(); prom.direction.divideScalar(l); return bryla.some(b => prom.intersectBox(b, vT) && vT.distanceTo(cam.position) < l - .3); }
function rysEtyk() {
  const on = stan.etyk && stan.tryb === 'orbit' && !lot, wn = stan.kond !== 'all' || stan.xray < .6, zaj = [];
  for (const q of etykiety) {
    let ok = on && (q.pok == null || wn && (stan.kond === 'parter' ? q.pok === 0 : stan.kond === 'dach' ? q.pok === 1 : true));
    if (ok && !wn && zaDomem(q.p)) ok = false;
    if (ok) { vE.copy(q.p).project(cam); ok = vE.z < 1 && Math.abs(vE.x) < .98 && Math.abs(vE.y) < .95; if (ok) { const x = (vE.x + 1) / 2 * innerWidth, y = (1 - vE.y) / 2 * innerHeight, w = q.e.textContent.length * 3.6 + 12; if (zaj.some(z => Math.abs(z[0] - x) < z[2] + w && Math.abs(z[1] - y) < 26)) ok = false; else { zaj.push([x, y, w]); q.e.style.transform = `translate(-50%,-50%) translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; } } }
    q.e.style.display = ok ? '' : 'none';
  }
}

async function start() {
  await postep('Wczytywanie modelu', .05);
  renderer = new THREE.WebGLRenderer({ canvas: $('#c'), antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: true });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping;
  scene = new THREE.Scene(); scene.fog = new THREE.Fog('#cfd8dc', 45, 135);
  cam = new THREE.PerspectiveCamera(42, 1, .3, 320);
  orbit = new OrbitControls(cam, renderer.domElement); Object.assign(orbit, { enableDamping: true, dampingFactor: .08, maxDistance: 70, minDistance: 1.5, maxPolarAngle: 1.75, zoomToCursor: true });
  lock = new PointerLockControls(cam, renderer.domElement);
  D = await dane('dj', true); await MeshoptDecoder.ready;
  D.H = new Int16Array((await dane('dh')).buffer);
  await postep('Bryła domu i wyposażenie', .3);
  bryly(await dane('db'));
  await postep('Instalacje', .6); instalacje();
  await postep('Ogród', .75); ROS = rosliny(D.ogrod); ROS.wiek(stan.wiek); scene.add(ROS.grupa);
  await postep('Światło', .9); lampy(); nieb = niebo(scene); post = postproces(renderer);
  ui(); wejscie(); rozmiar(); ustawCzas(); widocznosc(); opisy(); tryb('orbit', false); kadr('caly', true); orbit.update();
  renderer.setAnimationLoop(klatka);
  window.SPACER = { stan, skocz, tryb, kadr, idz, widocznosc, ustawCzas, przezroczyste, wskaz, klaw, cam, orbit, renderer, scene, drzwi, D, wys, get H() { return H; }, odswiez() { brudne = true; } };
  await postep('Gotowe', 1); $('#lad').classList.add('koniec'); document.body.classList.add('gotowe');
}
start().catch(e => { console.error(e); $('#ladT').textContent = 'Nie udało się uruchomić widoku 3D: ' + e.message + '. Potrzebna jest aktualna przeglądarka z WebGL 2.'; });
