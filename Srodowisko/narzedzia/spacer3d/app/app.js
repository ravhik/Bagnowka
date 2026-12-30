// Spacer 3D po domu Bagnówka. Układ sceny: x na wschód, y w górę od ±0,00, z na południe (−y projektu), metry.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { PointerLockControls } from 'three/addons/controls/PointerLockControls.js';
import { MeshoptDecoder } from 'meshoptimizer';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';
import { opisMaterialu, teksturyGotowe } from './tekstury.js';
import { podepnij, niebo, globalne, wDomu, U, MAKS, BARWA } from './swiatlo.js';
import { postproces } from './silnik.js';
import { lampy as zbiorLamp, BEZ_OKIEN } from './lampy.js';
import { runo } from './rosliny.js';
import { laduj, materialGlb, flora } from './modele.js';
import { smart } from './smart.js';

const $ = s => document.querySelector(s), el = (t, c, h) => { const e = document.createElement(t); if (c) e.className = c; if (h != null) e.innerHTML = h; return e; };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const bez = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const czasy = []; const postep = (t, p) => { czasy.push([t, Math.round(performance.now())]); $('#ladT').textContent = t; $('#ladP').style.transform = `scaleX(${p})`; return new Promise(r => setTimeout(r, 0)); };
const dotyk = matchMedia('(pointer: coarse)').matches;
const EYE = 1.7, ZP = 3.23;
// pod skosem poddasza człowiek się schyla: oczy najwyżej 15 cm pod sufitem (lico skosu z pomieszczeń 2.07 i 2.06)
const oczy = (x, y, h) => h < 3 ? EYE : Math.max(.9, Math.min(EYE, Math.max(6.66 - .577 * Math.abs(y + 8.48), y < -8.48 ? 6.35 - .577 * Math.abs(x - 13.45) : 0) - .15 - h));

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

const stan = { tryb: 'orbit', czas: 13, xray: 1, teren: 1, meble: true, ros: true, kond: 'all', wiek: '10', lampy: 'auto', ao: true, jakosc: 1, jakAuto: true, kolRur: false, inst: Object.fromEntries(Object.keys(GRUPY).map(k => [k, false])), etyk: true };

async function dane(id, tekst) {
  const e = document.getElementById(id), s = atob(e.textContent.trim()); e.remove();
  const b = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
  const r = new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip')));
  return tekst ? r.json() : new Uint8Array(await r.arrayBuffer());
}

const KIER = new THREE.Vector3();
let SH = null, SKL = null, renderer, scene, cam, orbit, lock, nieb, glob, post, ROS, RUN, D, H = null, brudne = true;
const mats = new Map(), partie = [], drzwi = [], inst = {}, swiatla = [], klik = [], emis = [];

function materialW(m, w, ob) {
  const k = m + '|' + w + (ob ? '|' + ob : '');
  if (!mats.has(k)) {
    const o = opisMaterialu(m), mt = podepnij(new THREE.MeshPhysicalMaterial({ side: THREE.DoubleSide, ...o.par }), { mak: o.mak, plytki: m === 'tynk' && w === 'sciany' });
    mt.userData = { baza: 1, kolor: mt.color.clone(), szklo: o.szklo, kafel: o.kafel, pion: o.pion, w };
    if (o.lampa) { mt.emissive = new THREE.Color('#ffdca8'); mt.emissiveIntensity = 0; emis.push([mt, 7, ob ?? '']); }
    mats.set(k, mt);
  }
  return mats.get(k);
}

// Siatka z indeksów: krawędzie ostrzejsze niż 38° łamane, UV w metrach wg dominującej osi normalnej
function geometria(P, I, kaf, prze, pion) {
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
  const op = new Float32Array(I.length * 3), on = new Int8Array(I.length * 4), ou = new Float32Array(I.length * 2), of = new Uint8Array(I.length * 4);
  for (let t = 0; t < nt; t++) {
    const x = fn[t * 3], y = fn[t * 3 + 1], z = fn[t * 3 + 2], l = Math.hypot(x, y, z) || 1, ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z);
    const A3 = [0, 1, 2].map(j => { const a = I[t * 3 + j] * 3, b = I[t * 3 + (j + 1) % 3] * 3; return Math.hypot(P[a] - P[b], P[a + 1] - P[b + 1], P[a + 2] - P[b + 2]); }), waski = l / Math.max(...A3, 1e-6) < .0078 ? 255 : 0;      // faza lub szczelina węższa niż 8 mm
    for (let j = 0; j < 3; j++) {
      const q = t * 3 + j, v = I[q]; of[q * 4] = waski;
      let sx = 0, sy = 0, sz = 0;
      for (let k = ile[v]; k < ile[v + 1]; k++) { const o = adj[k] * 3, m = Math.hypot(fn[o], fn[o + 1], fn[o + 2]) || 1; if ((fn[o] * x + fn[o + 1] * y + fn[o + 2] * z) / (m * l) > .788) { sx += fn[o]; sy += fn[o + 1]; sz += fn[o + 2]; } }
      const s = 127 / (Math.hypot(sx, sy, sz) || 1);
      on[q * 4] = sx * s; on[q * 4 + 1] = sy * s; on[q * 4 + 2] = sz * s;
      const X = op[q * 3] = P[v * 3], Y = op[q * 3 + 1] = P[v * 3 + 1], Z = op[q * 3 + 2] = P[v * 3 + 2];
      if (kaf) { const [a, b] = ay >= ax && ay >= az ? [X, Z] : ax > az ? pion ? [Y, Z] : [Z, Y] : pion ? [Y, X] : [X, Y]; ou[q * 2] = a / kaf[0]; ou[q * 2 + 1] = b / kaf[1]; }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(op, 3)); g.setAttribute('normal', new THREE.BufferAttribute(on, 4, true));
  g.setAttribute('faz', new THREE.BufferAttribute(of, 4, true));
  if (kaf) g.setAttribute('uv', new THREE.BufferAttribute(ou, 2));
  if (prze) g.translate(...prze);
  return g;
}

const zaw = new Map(), pocz = d => d.t === 'obrot' ? [-d.o[0], 0, d.o[1]] : d.t === 'brama' ? [0, -d.z, 0] : [0, 0, 0];
function zawiasy() {
  for (const [nazwa, k, dyn] of D.zawiasy) {
    const o = pocz(dyn), g = new THREE.Group(); g.userData = { k };
    if (o[0] || o[2]) g.position.set(-o[0], 0, -o[2]); else if (dyn.t === 'brama') g.position.y = dyn.z;
    scene.add(g);
    const d = { ...dyn, g, k, a: 0, cel: 0, nazwa, poz0: g.position.clone() };
    if (d.t === 'obrot') d.r = [d.c[0] - d.o[0], d.c[1] - d.o[1]];
    zaw.set(nazwa + k, d); drzwi.push(d);
  }
}
function bryly(bin) {
  zawiasy();
  for (const p of D.opis) {
    const v = new Uint8Array(p.n * 8), f = new Uint8Array(p.i * 4);
    MeshoptDecoder.decodeVertexBuffer(v, p.n, 8, bin.subarray(p.v[0], p.v[0] + p.v[1]));
    MeshoptDecoder.decodeIndexBuffer(f, p.i, 4, bin.subarray(p.f[0], p.f[0] + p.f[1]));
    const s = new Int16Array(v.buffer), u = p.s / 1000, P = new Float32Array(p.n * 3);
    for (let i = 0; i < p.n; i++) { P[i * 3] = s[i * 4] * u; P[i * 3 + 1] = s[i * 4 + 2] * u; P[i * 3 + 2] = -s[i * 4 + 1] * u; }
    const mt = materialW(p.m, p.w, p.ob);
    let o = null;
    if (p.dyn) o = pocz(p.dyn);
    const me = new THREE.Mesh(geometria(P, new Uint32Array(f.buffer), mt.userData.kafel, o, mt.userData.pion), mt);
    me.castShadow = !mt.userData.szklo && p.w !== 'podlogi' && !['laka'].includes(p.m); me.receiveShadow = true;
    me.userData = { w: p.w, k: p.k, el: p.el, x: p.x };
    if (p.dyn) {
      const nazwa = D.elementy[p.el[0][0]][0], kl = nazwa + p.k;
      zaw.get(kl).g.add(me);
    } else scene.add(me);
    partie.push(me); klik.push(me);
  }
}

// Modele z Blendera: zastępują bryły oznaczone w pakuj.mjs; skrzydła ruchome trafiają do istniejących zawiasów
let FL = null;
function modele({ W, L }) {
  const mt = new Map(), GG = new Map();
  for (const n of Object.keys(L)) {
    const S = []; W[n].traverse(o => { if (o.isMesh) S.push(o); });
    for (const o of S) {
      const e = o.userData, lm = e.lm ? L[n] : null, kl = [o.material.name, e.w, lm ? n : '', e.ob ?? ''].join('|');
      if (!mt.has(kl)) { const m = materialGlb(o.material, e.w, lm); mt.set(kl, m); mats.set('glb|' + kl, m); if (/^Dyfuzor LED/.test(m.name)) emis.push([m, /klosz/.test(m.name) ? 1.1 : 6, e.ob ?? '']); }
      const el = JSON.parse(e.el).map(([t, i, p]) => [D.elementy.push([t, p ?? null, e.w]) - 1, i]), d = e.dyn && zaw.get(e.dyn + e.k);
      if (e.dyn && !d) throw new Error('brak zawiasu: ' + e.dyn);
      o.material = mt.get(kl); o.userData = { w: e.w, k: e.k, el, glb: 1, ob: e.ob, pak: n === 'zewn' ? undefined : n }; if (n !== 'zewn') { o.geometry.computeBoundingBox(); if (!PAKI.has(n)) PAKI.set(n, new THREE.Box3()); PAKI.get(n).union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld)); } o.receiveShadow = true; o.castShadow = !['podlogi'].includes(e.w) && !o.material.userData.woda && !/^(Tynk|Sufit)/.test(o.material.name);
      (d ? d.g : scene).attach(o); partie.push(o); klik.push(o);
      if (!d && !o.material.userData.woda) { const k = [n, e.w, e.k].join('|'); if (!GG.has(k)) GG.set(k, []); GG.get(k).push(o); }
    }
  }
  for (const l of GG.values()) scalGlebie(l);
}

// Wstępny przebieg głębi: scalone siatki bez koloru rysowane najpierw, żeby drogi shader liczył tylko widoczne piksele. Jedna siatka na pokój i warstwę: osobne polecenie na każdy model kosztowało więcej, niż dawało.
function scalGlebie(L) {
  const nv = L.reduce((s, m) => s + m.geometry.attributes.position.count, 0), P = new Float32Array(nv * 3), I = [], v = V3(0, 0, 0), g = new THREE.BufferGeometry(); let o = 0;
  for (const m of L) { const a = m.geometry.attributes.position, x = m.geometry.index, i0 = I.length; for (let i = 0; i < a.count; i++) v.fromBufferAttribute(a, i).applyMatrix4(m.matrixWorld).toArray(P, (o + i) * 3); if (x) for (let i = 0; i < x.count; i++) I.push(x.getX(i) + o); else for (let i = 0; i < a.count; i++) I.push(i + o); o += a.count; m.userData.glebia = { g, i0, n: I.length - i0 }; }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(I); const d = new THREE.Mesh(g, mtG); d.renderOrder = -50; d.userData = { wzor: L[0] }; scene.add(d); glebia.push(d);
}
const glebia = [], mtG = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 });
function wstepna() {
  const G = new Map(), mt = mtG;
  for (const m of partie) { const u = m.userData; if (m.userData.glb || u.x || m.parent !== scene || m.material.userData.szklo || u.w in GRUPY) continue; const k = u.w + '|' + u.k; if (!G.has(k)) G.set(k, []); G.get(k).push(m); }
  for (const L of G.values()) {
    const P = new Float32Array(L.reduce((s, m) => s + m.geometry.attributes.position.array.length, 0)); let o = 0; for (const m of L) { P.set(m.geometry.attributes.position.array, o); o += m.geometry.attributes.position.array.length; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); const d = new THREE.Mesh(g, mt); d.renderOrder = -50; d.userData = { wzor: L[0] }; scene.add(d); glebia.push(d);
  }
}

// Rury i kanały: łamana wyciągnięta profilem okrągłym (z łukami na załamaniach) lub prostokątnym (z uciosem). UV: długość [m] i obwód 0…1.
function wyciagnij(tr) {
  const P = [], N = [], T2 = [], I = [], zak = [];
  for (const r of tr) {
    let p = r.p.map(q => V3(q[0], q[2], -q[1])).filter((q, i, a) => !i || q.distanceToSquared(a[i - 1]) > 1e-7);
    if (p.length < 2) continue;
    zak.push([r.id, I.length / 3]);
    const pr = Array.isArray(r.d);
    if (!pr && p.length > 2) {
      const L = [p[0]];
      for (let i = 1; i < p.length - 1; i++) {
        const a = p[i - 1].clone().sub(p[i]), b = p[i + 1].clone().sub(p[i]), la = a.length(), lb = b.length(), c = -a.dot(b) / (la * lb), q = Math.min(r.d * (r.d > .035 ? 1.4 : 3.2), la * .45, lb * .45);
        if (c > .93 || q < .004) { L.push(p[i]); continue; }
        const A = p[i].clone().addScaledVector(a, q / la), B = p[i].clone().addScaledVector(b, q / lb), n = r.d > .035 ? 5 : 3;
        for (let k = 0; k <= n; k++) { const t = k / n; L.push(A.clone().multiplyScalar((1 - t) ** 2).addScaledVector(p[i], 2 * t * (1 - t)).addScaledVector(B, t * t)); }
      }
      L.push(p.at(-1)); p = L;
    }
    const n = p.length, R = r.d / 2, ns = r.d > .06 ? 18 : r.d > .02 ? 10 : 6, kr = [];                       // profil: [x, y, nx, ny, v]
    if (pr) { const X = r.d[0] / 2, Y = r.d[1] / 2, K = [[X, Y], [-X, Y], [-X, -Y], [X, -Y]], F = [[0, 1], [-1, 0], [0, -1], [1, 0]]; for (let k = 0; k < 4; k++) kr.push([...K[k], ...F[k], k / 4], [...K[(k + 1) % 4], ...F[k], (k + 1) / 4]); }
    else for (let j = 0; j <= ns; j++) { const f = j / ns * 6.2832; kr.push([Math.cos(f) * R, Math.sin(f) * R, Math.cos(f), Math.sin(f), j / ns]); }
    const T = [], m = kr.length, o0 = P.length / 3; for (let i = 0; i < n - 1; i++) T.push(p[i + 1].clone().sub(p[i]).normalize());
    let bok = null, dl = 0;
    for (let i = 0; i < n; i++) {
      const a = T[Math.max(0, i - 1)], b = T[Math.min(n - 2, i)], t = a.clone().add(b); if (t.lengthSq() < 1e-4) t.copy(b); t.normalize();
      const c = Math.max(.35, a.dot(t));
      if (!bok) bok = Math.abs(b.y) > .9 ? V3(1, 0, 0) : V3(0, 1, 0).cross(b).normalize();
      else if (pr && Math.abs(b.y) < .9) bok = V3(0, 1, 0).cross(t).normalize();
      bok = bok.clone().addScaledVector(t, -bok.dot(t)).normalize();
      const up = t.clone().cross(bok).normalize(), zg = b.clone().sub(a).normalize(), zb = zg.lengthSq() > .5 ? Math.abs(zg.dot(bok)) : 0, zu = zg.lengthSq() > .5 ? Math.abs(zg.dot(up)) : 0;
      const kb = 1 + (1 / c - 1) * zb, ku = 1 + (1 / c - 1) * zu; if (i) dl += p[i].distanceTo(p[i - 1]);
      for (const [x, y, nx, ny, v] of kr) { const q = p[i].clone().addScaledVector(bok, x * kb).addScaledVector(up, y * ku); P.push(q.x, q.y, q.z); N.push(bok.x * nx + up.x * ny, bok.y * nx + up.y * ny, bok.z * nx + up.z * ny); T2.push(dl, v); }
    }
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < m - 1; j += pr ? 2 : 1) { const a = o0 + i * m + j; I.push(a, a + 1, a + 1 + m, a, a + 1 + m, a + m); }
    for (let j = 1; j < m - 1; j++) { I.push(o0, o0 + j + 1, o0 + j); const e = o0 + (n - 1) * m; I.push(e, e + j, e + j + 1); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T2, 2)); g.setIndex(I);
  return [g, zak];
}
const matInst = [];
const matI = (k, em = .32) => { const m = podepnij(new THREE.MeshPhysicalMaterial({ color: k, emissive: k, emissiveIntensity: em, roughness: .45, side: THREE.DoubleSide })); matInst.push(m); return m; };
// Materiał rzeczywisty instalacji: [barwa, metaliczność, chropowatość, typ faktury: 0 tworzywo, 1 ocynk spiralny, 2 miedź, 3 karbowana, 4 blacha]
function rodzaj({ w, t, d, k }) {
  if (Array.isArray(d)) return ['#c3c9cd', 1, .36, 4];
  if (w === 'wod') return ['#e2e5e6', 0, .34, 0];                                     // PE-RT/Al/PE-RT
  if (w === 'co') return ['#e9e0cd', 0, .32, 0];                                      // PE-Xa, mleczna
  if (w === 'kan') return k == null ? ['#b5602d', 0, .42, 0] : ['#9da1a4', 0, .4, 0]; // PVC-U w gruncie, PP HT w domu
  if (w === 'went') return t === 'kominek' ? ['#2c2d2f', .7, .42, 0] : d < .12 ? ['#d7dfe2', 0, .42, 3] : ['#c3c9cd', 1, .34, 1];
  if (t === 'czynnik') return ['#e08e62', 1, .2, 2];
  if (t === 'skropliny') return ['#c9cdd0', 0, .4, 0];
  if (w === 'deszcz') return ['#8e9397', 0, .42, 0];
  if (w === 'pc' || w === 'naw' || w === 'elogr') return ['#1d1e20', 0, .36, w === 'elogr' ? 3 : 0];     // PE
  return d >= .018 ? [t === '230' ? '#8d9397' : '#d9dadb', 0, .5, 3] : ['#dcdcd8', 0, .46, 0];             // peszle zbiorcze i przewody
}
function matRury(r, op, d) {
  const [c, me, ro, typ] = r.mat, kol = KOL[r.t], m = podepnij(new THREE.MeshPhysicalMaterial({ color: c, metalness: me, roughness: ro, emissive: kol, emissiveIntensity: .3, side: THREE.DoubleSide, ...(typ === 0 ? { clearcoat: .25, clearcoatRoughness: .2 } : {}) }), { rura: { typ, kol, op, ob: Math.PI * d } });
  matInst.push(m); return m;
}

function instalacje() {
  for (const k of Object.keys(GRUPY)) { inst[k] = new THREE.Group(); inst[k].name = k; inst[k].visible = false; scene.add(inst[k]); }
  const po = new Map(), ob = new Map();
  D.rury.forEach((r, i) => {
    r.id = i; r.mat = rodzaj(r); const d = Array.isArray(r.d) ? Math.max(...r.d) : r.d, kl = d > .1 ? 2 : d > .025 ? 1 : 0, k = [r.w, r.t, r.k ?? 9, r.mat.join(), kl].join('|');
    if (!po.has(k)) po.set(k, []); po.get(k).push(r);
    if (['wod', 'kan', 'went', 'klim'].includes(r.w) && r.k != null && !Array.isArray(r.d) && d > .02) for (let j = 1; j < r.p.length; j++) {   // obejmy co ok. 0,9 m
      const a = V3(r.p[j - 1][0], r.p[j - 1][2], -r.p[j - 1][1]), b = V3(r.p[j][0], r.p[j][2], -r.p[j][1]), l = a.distanceTo(b); if (l < .45 || Math.min(a.y, b.y) < (r.k ? 3.1 : -.05)) continue;
      const n = Math.max(1, Math.round(l / .9)), q = r.w + '|' + r.k; if (!ob.has(q)) ob.set(q, []); for (let i = 0; i < n; i++) ob.get(q).push([a.clone().lerp(b, (i + .5) / n), b.clone().sub(a).normalize(), d / 2]);
    }
  });
  for (const L of po.values()) {
    const r = L[0], d = Array.isArray(r.d) ? .16 : r.d, [g, zak] = wyciagnij(L), m = new THREE.Mesh(g, matRury(r, d > .1 ? .05 : d > .025 ? .035 : .03, d));
    m.castShadow = m.receiveShadow = true; m.userData = { rury: zak, w: r.w, k: r.k ?? 9 }; inst[r.w].add(m); klik.push(m);
  }
  const obr = mergeGeometries([new THREE.LatheGeometry([[1.0, -.5], [1.10, -.36], [1.10, .36], [1.0, .5]].map(q => new THREE.Vector2(...q)), 20), new THREE.BoxGeometry(.5, .7, .34).translate(1.28, 0, 0), new THREE.CylinderGeometry(.1, .1, 1.5, 8).rotateX(Math.PI / 2).translate(1.36, 0, 0)]);
  const stal = podepnij(new THREE.MeshPhysicalMaterial({ color: '#c9cdd0', metalness: 1, roughness: .3, side: THREE.DoubleSide })), M1 = new THREE.Matrix4(), q1 = new THREE.Quaternion(); matInst.push(stal);
  for (const [q, L] of ob) { const [w, k] = q.split('|'), i = new THREE.InstancedMesh(obr, stal, L.length); L.forEach(([p, t, R], j) => i.setMatrixAt(j, M1.compose(p, q1.setFromUnitVectors(V3(0, 1, 0), t), V3(R, .022, R)))); i.userData = { w, k: +k }; i.castShadow = i.receiveShadow = true; inst[w].add(i); }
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
const refl = [], okna = [];                          // reflektory z cieniem w bieżącym pokoju, RectAreaLight w jego oknach
function lampy() {
  for (const l of zbiorLamp(D.pokoje, D.punkty, D.ogrod)) swiatla.push({ p: V3(...l.p), m: l.m, c: l.c, b: l.b.map(q => V3(...q)), pok: l.pok, dom: !!l.pok, k: l.k ?? 0 });
  const O = D.ogrod;
  // widoczne punkty świetlne w ogrodzie
  const M = new THREE.Matrix4(), g = new THREE.SphereGeometry(.035, 10, 8), mt = podepnij(new THREE.MeshPhysicalMaterial({ color: '#fff0d0', emissive: '#ffca80', emissiveIntensity: 0 })); emis.push([mt, 11]);
  const i = new THREE.InstancedMesh(g, mt, O.oprawy.length); O.oprawy.forEach((q, j) => i.setMatrixAt(j, M.makeTranslation(q.x, q.g[0] === 'O' && q.z < .2 ? .03 : q.z - .06, -q.y))); scene.add(i);
  for (const l of O.linie) for (const q of l.p) { const [gg] = wyciagnij([{ id: 0, d: .012, p: q.map(a => [...a, l.z]) }]); scene.add(new THREE.Mesh(gg, mt)); }
  RectAreaLightUniformsLib.init();
  for (let i = 0; i < 3; i++) {
    const s = new THREE.SpotLight(new THREE.Color(...BARWA), 0, 0, 1.22, 1, 2); s.castShadow = true; s.shadow.mapSize.set(1024, 1024); s.shadow.camera.near = .3; s.shadow.camera.far = 7; s.shadow.bias = -.0006; s.shadow.normalBias = .02; s.shadow.autoUpdate = false; s.shadow.radius = 3; refl.push(s);
    okna.push(new THREE.RectAreaLight('#fff', 0, 1, 1));
  }
}
// ---------------------------------------------------------------- pokój, w którym stoi kamera: odbicia, okna, reflektory
const odbicia = new Map(), DZIENNA_ID = new Set(['1.09', '1.10', '1.11']); let pokB = null, strefaB = null, pokCzas = 0, pokOdbOk = false;
const strefaPokoju = p => !p ? null : DZIENNA_ID.has(p.id) ? { id: 'dzienna', b: [2.6, -17.32, 13.46, -8.56], z: [0, 2.8], poms: D.pokoje.filter(q => DZIENNA_ID.has(q.id)), c: [10.4, -12.6, 0] } : { id: p.id, b: p.b, z: p.z, poms: [p], c: [(p.b[0] + p.b[2]) / 2, (p.b[1] + p.b[3]) / 2, +(p.id[0] === '2')] };
function wPokoju() { return stan.tryb !== 'spacer' || !H ? null : D.pokoje.find(q => +(q.id[0] === '2') === H.k && H.x > q.b[0] - .06 && H.x < q.b[2] + .06 && H.y > q.b[1] - .06 && H.y < q.b[3] + .06 && Math.abs(H.h - (H.k ? ZP : 0)) < .4 && wPoly(q.obrys, H.x, H.y)) ?? null; }
function ustawPokoj(p) {
  pokB = p;
  const st = strefaPokoju(p);
  if (st?.id === strefaB?.id) { swiatloOkien(); return; }
  strefaB = st; pokCzas = 0; pokOdbOk = false;
  if (!st) { U.uPm.value = 0; U.uPb0.value.set(1e3, 1e3, 1e3); U.uPb1.value.set(1e3, 1e3, 1e3); okna.forEach(o => { o.intensity = 0; }); return; }
  if (odbicia.has(st.id)) { const o = odbicia.get(st.id); U.uPok.value = o.t.texture; U.uPc.value.copy(o.c); U.uPm.value = 1; pokOdbOk = true; }
  U.uPb0.value.set(st.b[0] - .06, st.z[0] - .08, -st.b[3] - .06); U.uPb1.value.set(st.b[2] + .06, st.z[1] + .12, -st.b[1] + .06);
  const L = D.okna.map(o => ({ a: V3(o[0], o[2], -o[4]), b: V3(o[3], o[5], -o[1]) })).map(o => ({ ...o, c: o.a.clone().add(o.b).multiplyScalar(.5), s: o.b.clone().sub(o.a) })).filter(o => {
    if (Math.min(o.s.x, o.s.z) > .2 || o.s.y < .5) return false;
    const n = o.s.x < o.s.z ? V3(Math.sign((st.b[0] + st.b[2]) / 2 - o.c.x), 0, 0) : V3(0, 0, Math.sign(-(st.b[1] + st.b[3]) / 2 - o.c.z)); o.n = n;
    return o.c.x > st.b[0] - .5 && o.c.x < st.b[2] + .5 && -o.c.z > st.b[1] - .5 && -o.c.z < st.b[3] + .5 && o.c.y > st.z[0] && o.c.y < st.z[1] + .3 && !wDomu(o.c.clone().addScaledVector(n, -.7));
  }).sort((a, b) => b.s.y * (b.s.x + b.s.z) - a.s.y * (a.s.x + a.s.z)).slice(0, 3);
  okna.forEach((q, i) => { const o = L[i]; q.intensity = 0; q.userData.wl = !!o; if (!o) return; q.width = Math.max(o.s.x, o.s.z); q.height = o.s.y; q.position.copy(o.c).addScaledVector(o.n, .1); q.lookAt(o.c.clone().add(o.n)); });
  swiatloOkien();
}
function swiatloOkien() { const s = nieb.dane; okna.forEach(q => { if (!q.userData.wl) { q.intensity = 0; return; } const c = s.sr.map((v, k) => v * .55 + s.hor[k] * .25), m = Math.max(...c, 1e-4); q.color.setRGB(...c.map(v => v / m)); q.intensity = m * (strefaB?.id === 'dzienna' ? (SH.niebo('1.09') + SH.niebo('1.10')) / 2 : pokB ? SH.niebo(pokB.id) : 1); }); }
function zdejmijOdbicie() {                          // sześcian odbić ze środka pokoju, filtrowany PMREM, z korekcją na obrys pokoju
  const st = strefaB; if (!st) return;
  if (!odbicia.has(st.id)) {
    const n = najblizsze(st.c[0], st.c[1], st.c[2]), c = V3(n.x, st.z[0] + 1.45, -n.y);
    const ok = U.uOkno.value; U.uOkno.value = 1; U.uPm.value = 0; const rv = RUN.grupa.visible, t = nieb.pm.fromScene(scene, 0, .05, 600, { size: stan.jakosc === 2 ? 512 : 256, position: c }); RUN.grupa.visible = rv; U.uOkno.value = ok; odbicia.set(st.id, { t, c });
    if (odbicia.size > 5) { const [k, o] = odbicia.entries().next().value; o.t.dispose(); odbicia.delete(k); }
  }
  const o = odbicia.get(st.id); U.uPok.value = o.t.texture; U.uPc.value.copy(o.c); U.uPm.value = 1; pokOdbOk = true;
}
const zapomnijOdbicia = () => { U.uPm.value = 0; pokCzas = 0; pokOdbOk = false; for (const o of odbicia.values()) o.t.dispose(); odbicia.clear(); };
let ciemno = 0, ostR = '';
const swieci = () => stan.lampy === 'wl' ? 1 : stan.lampy === 'wyl' ? 0 : ciemno;      // ogród i otoczenie domu; pokoje: SH.F
const moc = s => s.pok ? SH.F[s.pok] ?? 0 : swieci();
function wybierzLampy() {
  const c = stan.tryb === 'spacer' ? cam.position : orbit.target.clone().lerp(cam.position, .25), k = H?.k ?? 0;
  const L = swiatla.filter(s => moc(s) > .01 && widK(s.dom ? (s.k ? 1 : 0) : 9)).map(s => [s.p.distanceTo(c) + (stan.tryb === 'spacer' && s.dom && s.k !== k ? 8 : 0), s]).sort((a, b) => a[0] - b[0]).slice(0, stan.jakosc ? MAKS : 8);
  // Pokoje z mapą światła Cycles (uLm) mają już wypalone miękkie cienie wszystkich obwodów: dynamiczne SpotLighty powodowały skoki cieni przy chodzeniu
  const maLm = pokB && SKL?.P[pakPok(pokB.id)];
  const R = stan.jakosc === 2 && pokB && pokB.id !== '2.07' && !maLm ? swiatla.filter(s => s.pok === pokB.id && moc(s) > .01).sort((a, b) => a.p.x - b.p.x || a.p.z - b.p.z).slice(0, 3) : [];
  refl.forEach((r, i) => { const s = R[i]; r.intensity = s ? s.m * moc(s) * .8 : 0; if (s) { r.position.copy(s.p); r.target.position.set(s.p.x, s.p.y - 1, s.p.z); r.target.updateMatrixWorld(); } });
  const kl = R.map(s => s.p.toArray().join()).join(';'); if (kl !== ostR) { ostR = kl; refl.forEach(r => { r.shadow.needsUpdate = true; }); }
  U.uN.value = L.length;
  L.forEach(([, s], i) => { const a = U.uL.value, j = i * 16, m = s.m * moc(s); a[j] = s.p.x; a[j + 1] = s.p.y; a[j + 2] = s.p.z; a[j + 3] = R.includes(s) ? .3 : 1; for (let k = 0; k < 3; k++) a[j + 4 + k] = BARWA[k] * m; s.b[0].toArray(a, j + 8); s.b[1].toArray(a, j + 12); });
}

// ---------------------------------------------------------------- widoczność
const widK = k => k === 9 || stan.kond === 'all' || (stan.kond === 'dach' ? k < 2 : k < 1);
// Wnętrza: w spacerze tylko pokoje w zasięgu wzroku, z zewnątrz tylko te, które widać przez okna z bliska; reszta nie obciąża karty
const PAKI = new Map(); let widPak = '', L_POK = false;
const POK_PAK = { '1.01': 'wejscie', '1.02': 'wejscie', '1.12': 'wejscie', '1.03': 'pralnia', '1.04': 'gabinet', '1.05': 'lazienka', '1.06': 'sypialnia', '1.07': 'sypialnia', '1.08': 'wc', '1.09': 'salon', '1.10': 'dzienna', '1.11': 'dzienna', '1.13': 'spizarnia', '1.14': 'techniczne', '1.15': 'garaz' }, pakPok = id => POK_PAK[id] ?? 'p' + id.replace('.', '');
// przejścia bez drzwi i przeszklenia wewnętrzne: widać je zawsze razem
const RAZEM = { dzienna: ['salon', 'p201', 'wejscie'], salon: ['dzienna', 'p201'], p201: ['dzienna', 'salon', 'wejscie'], wejscie: ['dzienna'], garaz: ['spizarnia'], spizarnia: ['garaz'] };
let otwory = null;
function przygotujOtwory() {                       // okna i drzwi zewnętrzne: środek, kierunek na zewnątrz, pokój; drzwi wewnętrzne: pokoje po obu stronach
  const pokoj = (x, y, k) => D.pokoje.find(q => +(q.id[0] === '2') === k && wPoly(q.obrys, x, y)), O = [];
  for (const o of D.okna) {
    const c = V3((o[0] + o[3]) / 2, (o[2] + o[5]) / 2, -(o[1] + o[4]) / 2), k = +(c.y > 3.1), sx = o[3] - o[0], sy = o[4] - o[1];
    if (Math.min(sx, sy) > .2) { const n = -c.z < -13 ? V3(Math.sign(c.x - 13.45) * .5, .866, 0) : V3(0, .866, -Math.sign(-c.z + 8.48) * .5), p = pokoj(c.x, -c.z, k); if (p) O.push({ c, n, pak: pakPok(p.id) }); continue; }
    const n = sx < sy ? V3(1, 0, 0) : V3(0, 0, 1), a = pokoj(c.x + n.x * .7, -c.z - n.z * .7, k), b = pokoj(c.x - n.x * .7, -c.z + n.z * .7, k);
    if (a && b || !a && !b) continue; if (a) n.negate(); O.push({ c, n, pak: pakPok((a || b).id) });
  }
  O.push({ c: V3(3.23, 1.2, .145), n: V3(0, 0, -1), pak: 'garaz' }, { c: V3(10.68, 1.1, 4.7), n: V3(0, 0, -1), pak: 'wejscie' });
  const W = drzwi.map(d => ({ d, paki: [...new Set([.35, .7, 1.1].flatMap(r => [[r, 0], [-r, 0], [0, r], [0, -r]]).map(q => pokoj(d.c[0] + q[0], d.c[1] + q[1], d.k)).filter(Boolean).map(p => pakPok(p.id)))] })).filter(w => w.paki.length > 1);
  return { O, W };
}
function pakiety() {
  const c = cam.position, spac = stan.tryb === 'spacer', wn = spac && wDomu(c), W = new Set(); otwory ??= przygotujOtwory();
  const dodaj = n => { if (W.has(n) || !PAKI.has(n)) return false; W.add(n); (RAZEM[n] ?? []).forEach(q => PAKI.has(q) && W.add(q)); return true; };
  if (stan.xray < .6 || stan.kond !== 'all' || stan.wszystko) PAKI.forEach((_, n) => W.add(n));
  else if (wn && pokB) { dodaj(pakPok(pokB.id)); for (let i = 0, z = true; z && i < 4; i++) { z = false; for (const w of otwory.W) if ((w.d.a > 0 || w.d.cel) && w.paki.some(n => W.has(n))) for (const n of w.paki) z = dodaj(n) || z; } }
  else if (wn) for (const [n, b] of PAKI) { const dx = Math.max(b.min.x - c.x, 0, c.x - b.max.x), dz = Math.max(b.min.z - c.z, 0, c.z - b.max.z), pion = c.y > b.min.y - 1.2 && c.y < b.max.y + 1.2 || /^(dzienna|p201)$/.test(n); if (pion && Math.hypot(dx, dz) < (/^(dzienna|salon|wejscie|p201)$/.test(n) ? 9 : 4.5)) W.add(n); }      // próg drzwi, schody
  else for (const o of otwory.O) if ((c.x - o.c.x) * o.n.x + (c.y - o.c.y) * o.n.y + (c.z - o.c.z) * o.n.z > -.1 && Math.hypot(c.x - o.c.x, c.z - o.c.z) < (spac ? 18 : 26)) dodaj(o.pak);
  L_POK = wn && PAKI.size > 3; const k = [...W].sort().join(); if (k === widPak) return false; widPak = k; widocznosc([...W]); return true;
}
let widW = null;
function widocznosc(W) {
  if (Array.isArray(W)) widW = new Set(W);
  const XR = new Set(['sciany', 'stropy', 'dach', 'podlogi', 'konstrukcja', 'stolarka']);
  for (const m of partie) {
    const u = m.userData, mb = u.w === 'wyposazenie' ? stan.meble : true;
    m.visible = !(u.pak && widW && !widW.has(u.pak)) && !(u.x && stan.xray >= .6) && (u.w in inst ? true : widK(u.k)) && mb && (XR.has(u.w) ? stan.xray > .02 : u.w === 'ogrod' ? stan.teren > .02 : true);
  }
  for (const m of mats.values()) {
    const u = m.userData, a = XR.has(u.w) ? stan.xray : u.w === 'ogrod' ? stan.teren : 1;
    if (u.szklo) {                                                  // samo odbicie i lekkie przyciemnienie
      const tr = false;      // transmisja three.js rysuje całą scenę drugi raz i rozmywa widok; czysta szyba zespolona: odbicie i lekkie przyciemnienie
      m.transmission = tr ? .9 : 0; m.transparent = !tr; m.opacity = tr ? 1 : .1; m.color.copy(u.kolor); if (!tr) m.color.multiplyScalar(.04);
      m.blendSrc = tr ? THREE.SrcAlphaFactor : THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.envMapIntensity = Math.max(.3, a); continue;
    }
    const o = (a < .6 ? a * a * 1.2 + a * .28 : a) * (u.woda ? u.krycie ?? .55 : 1), t = a < .995 || u.woda;
    m.transparent = t; m.opacity = o; m.depthWrite = !t;
  }
  const nad = stan.xray < .6 || stan.teren < .6;                 // w X-Ray instalacje rysowane po duchach ścian, żeby nie bladły
  for (const m of matInst) m.transparent = nad;
  for (const [k, g] of Object.entries(inst)) { g.visible = stan.inst[k]; for (const c of g.children) if (c.userData.k != null) c.visible = widK(c.userData.k); }
  for (const d of glebia) d.visible = !stan.ao && stan.jakosc === 0 && d.userData.wzor.visible && !d.userData.wzor.material.transparent;
  ROS.grupa.visible = stan.ros; U.uIn.value = stan.xray < .6 ? 2.3 : 0; RUN.grupa.visible = stan.ros && stan.teren > .9; if (!Array.isArray(W)) { zapomnijOdbicia(); nieb.sun.shadow.needsUpdate = true; }      // zmiana widocznych pokoi nie kasuje odbić ani cieni słońca
  brudne = true;
}
let ostN = null;
// skutek zmiany w Smart Home: mapy światła pokoi, świecące oprawy, sondy, odbicia
function poziomy(z) {
  if (z.sondy && ostN) glob.ustaw(stan.czas, ostN.niebo, ostN.slonce, swieci(), D.pokoje.map(p => SH.F[p.id] ?? 0), D.pokoje.map(p => SH.niebo(p.id)));
  if (z.rusz) { const on = swieci(); for (const [m, i, ob] of emis) m.emissiveIntensity = i * (ob === undefined ? on : ob ? SH.akt[ob] : 0); }
  if (z.cien) { nieb.sun.shadow.needsUpdate = true; swiatloOkien(); }
  if (z.koniec) { zapomnijOdbicia(); pokCzas = 1; refl.forEach(r => { r.shadow.needsUpdate = true; }); }
  return z.rusz;
}
const OKNO_PAKU = { gabinet: '1.04', sypialnia: '1.07', salon: '1.09', dzienna: '1.10', lazienka: '1.05' };
function mapy() { let r = false; for (const p of Object.values(SKL.P)) if (p.n === 'zewn' || !widW || widW.has(p.n)) r = SKL.zloz(p, SH.akt, OKNO_PAKU[p.n] ? SH.niebo(OKNO_PAKU[p.n]) : 1) || r; return r; }
let czasB = false, envT = 0, Ezew = 1, eksp = 1;
function ustawCzas(pelne) {
  const s = nieb.ustaw(stan.czas); ciemno = clamp(1 - s.dz * 1.25, 0, 1); Ezew = s.Ezew;
  ostN = s; SH.ustawCiemno(Math.max(ciemno, clamp((11 - s.a) / 9, 0, 1))); poziomy(SH.krok(0, null));
  if (nieb.dane && pokB) swiatloOkien();
  if (D && glob) { const ce = celEksp(); if (Math.abs(ce - eksp) > Math.max(ce, eksp) * .35) eksp = ce; }
  zapomnijOdbicia(); refl.forEach(r => { r.shadow.needsUpdate = true; });
  if (pelne === true) nieb.otoczenie(stan.jakosc === 2 ? 512 : 256); else envT = .16;
  const g = Math.floor(stan.czas), mi = Math.round((stan.czas - g) * 60);
  brudne = true;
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
  cam.position.set(n.x, n.h + oczy(n.x, n.y, n.h), -n.y); cam.lookAt(cx, cz ?? n.h + EYE - .28, -cy);
  drzwi.forEach(d => { if (d.k === k) ruchDrzwi(d, 1); });
  brudne = true; wybierzLampy();
}
function ruchDrzwi(d, dt) {
  if (stan.tryb !== 'spacer' && d.wym == null) d.cel = 0;
  else {
    const o = Math.hypot(H.x - d.c[0], H.y - d.c[1]), z = Math.abs(H.h - (d.k ? ZP : 0)) < 1.2;
    const c = d.wym != null ? d.wym : z && o < (d.t === 'brama' ? 3.6 : 1.55) ? 1 : z && d.cel && o < (d.t === 'brama' ? 4 : 1.8) ? 1 : 0;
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
  if (t === 'orbit') { if (lock.isLocked) lock.unlock(); cam.near = .3; cam.far = 620; cam.fov = 42; if (ustaw) kadr('caly'); if (H) drzwi.forEach(d => ruchDrzwi(d, 1)); }
  else {
    cam.near = .12; cam.far = 360; cam.fov = 68;
    if (stan.kond !== 'all') { stan.kond = 'all'; $('#kond').value = 'all'; widocznosc(); }
    if (ustaw) { if (H) { cam.position.set(H.x, H.h + oczy(H.x, H.y, H.h), -H.y); } else idz(10.7, 2.2, 0, 10.6, -4, 1.5); }
  }
  cam.updateProjectionMatrix(); ustawCzas(); brudne = true;
}
const KADRY = { caly: [[-9, 13, 29], [8.6, 1, 12]], front: [[1.5, 8, -15], [9, 1, 7]], gora: [[8.5, 34, 12.6], [8.5, 0, 12.4]], ogrod: [[24, 9, 34], [7, 0, 18]] };
// ekspozycja dopasowana do miejsca: w domu próbkujemy tylko bieżący pokój / otwartą strefę (promień zatrzymuje się na ścianie, żeby sąsiedni pokój nie powodował skoków jasności)
const vJ = V3(0, 0, 0), dJ = V3(0, 0, 0);
let najJasn = 0;
function wStrefie(x, y) { return strefaB ? strefaB.poms.some(q => x > q.b[0] + .08 && x < q.b[2] - .08 && y > q.b[1] + .08 && y < q.b[3] - .08 && wPoly(q.obrys, x, y)) : false; }
function jasnoscKadru() {
  const j0 = Math.max(.02, glob.jasnosc(cam.position));
  let s = Math.log(j0) * 2.5, w = 2.5; najJasn = j0;
  cam.getWorldDirection(dJ);
  for (const d of [.55, 1.15, 1.85]) {
    vJ.copy(cam.position).addScaledVector(dJ, d);
    vJ.y = Math.max(cam.position.y - .7, Math.min(cam.position.y + .3, vJ.y));
    if (!wDomu(vJ) || (strefaB && !wStrefie(vJ.x, -vJ.z))) break;
    const j = Math.max(.02, glob.jasnosc(vJ));
    najJasn = Math.max(najJasn, j);
    s += Math.log(j); w += 1;
  }
  return Math.exp(s / w);
}
// patrząc w cień (taras, wnęka wejścia) przysłona otwiera się najwyżej o ok. 2/3 działki
function cienKadru() { if (stan.tryb !== 'spacer' || ciemno > .5) return 1; let s = 0; cam.getWorldDirection(dJ); for (const d of [1.5, 3, 5, 8]) { vJ.copy(cam.position).addScaledVector(dJ, d); vJ.y = 1.2; s += Math.min(1, (wDomu(vJ) ? 0 : glob.jasnosc(vJ)) / Math.max(1e-4, dostNieba())) / 4; } return 1 + .55 * (1 - s) * (1 - ciemno * 2); }
const dostNieba = () => { const q = ostN?.niebo; return q ? (q[0] + q[1] + q[2]) / 3 * Math.PI : 1; };
function celEksp() {
  if (U.uIn.value) return stan.tryb === 'spacer' ? .5 : .6;
  const on = swieci(), w = stan.tryb === 'spacer' && wDomu(cam.position);
  const lo = !pokB ? on : strefaB?.id === 'dzienna' ? Math.max(SH.F['1.09'] ?? 0, SH.F['1.10'] ?? 0, SH.F['1.11'] ?? 0) : SH.F[pokB.id] ?? on;
  const E = w ? jasnoscKadru() * (1 + lo * .8) + lo * 1.4 : Ezew + on * .12;
  const pr = w ? 1 - (stan.lampy === 'auto' && pokB && BEZ_OKIEN.has(pokB.id) ? 1 : ciemno) * (1 - Math.pow(Math.max(lo, .004), .24)) : 1;      // przygaszone światło ma zostać przygaszone: oko nie wyrównuje całej różnicy
  const maxW = Math.min(Math.max(1.2, 7.5 * Math.pow(najJasn, -.55)), 9 + (pokB && BEZ_OKIEN.has(pokB.id) ? 0 : 12) * (1 - ciemno) * (1 - Math.min(1, lo)));
  return pr * clamp(w ? (L_POK ? 2.15 : 1.85) * (1 + .35 * (ostN?.zl ?? 0) * (1 - Math.min(1, lo))) * Math.pow(Math.max(E, .02), -.55) : cienKadru() * 1.5 * Math.pow(Math.max(E, 1e-4), -.52), .3, w ? maxW : ciemno > .97 ? 2.8 : 3.6);
}
function jakosc(q) {
  stan.jakosc = q; stopien = 0; post.jakosc(q); U.uTan.value = q ? 0 : 1;
  for (const l of refl) q === 2 ? scene.add(l, l.target) : scene.remove(l, l.target);
  for (const l of okna) q === 2 ? scene.add(l) : scene.remove(l);
  nieb.sun.shadow.mapSize.setScalar(q ? 4096 : 2048); nieb.sun.shadow.map?.dispose(); nieb.sun.shadow.map = null;
  skala = 1; rozmiar(); ustawCzas(true); widocznosc(); ostR = '';
}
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
    if (u.ob && RECZNE.has(u.ob)) return SH.wykonaj({ n: SH.OB[u.ob].n, tog: [u.ob] });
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
  if (id === '2.07') return idz(8.6, -11.3, 1, 3, -12, 4.2);        // przy ściance, gdzie strych jest najwyższy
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
  $('#ao').onchange = e => { stan.ao = e.target.checked; widocznosc(); };
  $('#kond').onchange = e => { stan.kond = e.target.value; if (stan.kond !== 'all' && stan.tryb !== 'orbit') tryb('orbit'); widocznosc(); };
  $('#wiek').onchange = e => { stan.wiek = e.target.value; FL.wiek(stan.wiek); nieb.sun.shadow.needsUpdate = brudne = true; };
  $('#lam').onchange = e => { stan.lampy = e.target.value; SH.reset(false); ustawCzas(); };
  $('#czas').oninput = e => { stan.czas = +e.target.value; czasB = true; };
  $('#jak').onchange = e => { stan.jakAuto = e.target.value === 'auto'; jakosc(stan.jakAuto ? dobierz() : +e.target.value); };
  $('#rur').onchange = e => { stan.kolRur = e.target.value === '1'; ustawRury(); };
  document.querySelectorAll('[data-pora]').forEach(b => b.onclick = () => { stan.czas = +b.dataset.pora; $('#czas').value = stan.czas; ustawCzas(); brudne = true; });
  document.querySelectorAll('button[data-tryb]').forEach(b => b.onclick = () => tryb(b.dataset.tryb));
  document.querySelectorAll('[data-kadr]').forEach(b => b.onclick = () => { if (stan.tryb !== 'orbit') tryb('orbit', false); kadr(b.dataset.kadr); });
  const S = $('#skroty');
  for (const [n, id] of SKROT) { const b = el('button', '', n); b.onclick = () => skocz(id); S.append(b); }
  const M = $('#miejsca'); M.append(new Option('Przejdź do…', ''));
  for (const [t, f] of [['Parter', p => p.id[0] === '1'], ['Poddasze', p => p.id[0] === '2']]) { const g = el('optgroup'); g.label = t; D.pokoje.filter(f).forEach(p => g.append(new Option(`${p.id} ${NAZ[p.id] ?? p.n}`, p.id))); M.append(g); }
  const g = el('optgroup'); g.label = 'Teren'; OGR.forEach((o, i) => g.append(new Option(o[0], 'o' + i))); M.append(g);
  M.onchange = () => { if (M.value) skocz(M.value); M.value = ''; M.blur(); };
  if (innerHeight < 520 || innerWidth < 700) setTimeout(() => document.querySelector('[data-zw="prawy"]').click());       // telefon: panel zwinięty na start
  document.querySelectorAll('[data-zw]').forEach(b => b.onclick = () => { const p = document.getElementById(b.dataset.zw), z = p.classList.toggle('zw'); b.setAttribute('aria-expanded', !z); b.textContent = z ? 'Rozwiń' : 'Zwiń'; });
  if (innerWidth < 900) document.querySelectorAll('[data-zw]').forEach(b => b.click());
  // etykiety w widoku z lotu ptaka
  const E = $('#etyk');
  for (const p of D.pokoje) etykiety.push({ e: E.appendChild(el('button', '', NAZ[p.id] ?? p.n)), p: V3(p.cel[0], p.z[0] + 1.1, -p.cel[1]), id: p.id, pok: +(p.id[0] === '2') });
  OGR.forEach((o, i) => etykiety.push({ e: E.appendChild(el('button', 'og', o[0])), p: V3(i === 2 || i === 4 || i > 5 ? o[3] : o[1], .8, -(i === 2 || i === 4 || i > 5 ? o[4] : o[2])), id: 'o' + i }));
  etykiety.forEach(q => q.e.onclick = () => skocz(q.id)); panelUi();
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
// klawisz ścienny pod kursorem albo pod celownikiem
const mysz = { x: 9, y: 9, jest: false }, RECZNE = new Set(['L2.02', 'L2.04', 'L2.05', 'GrW', 'PG2', 'S5', 'Sa1']); let kominT = 0;
function podKlawisz(x, y) { if (stan.tryb !== 'spacer' || !H || Math.abs(x) > 1) return null; ray.setFromCamera(new THREE.Vector2(x, y), cam); return SH.podPromieniem(ray.ray, pokB?.id ?? null); }
function celownik() {
  const n = SH.wcisniety(), q = n ? n.q : lock.isLocked ? podKlawisz(0, 0) : mysz.jest ? podKlawisz(mysz.x, mysz.y) : null, e = $('#podp');
  if (SH.zaznacz(q)) { brudne = true; renderer.domElement.style.cursor = q ? 'pointer' : ''; if (q) { const [a, b, c] = SH.opis(q); e.innerHTML = `<b>${bez(a)}</b>${b ? `<span>${bez(b)}</span>` : ''}${c ? `<small>${bez(c)}</small>` : ''}`; } }
  e.hidden = !q; if (q) { vE.copy(q.s.c); vE.y -= q.s.wy / 2 + .02; vE.project(cam); e.style.transform = `translate(-50%, 8px) translate(${((vE.x + 1) / 2 * innerWidth).toFixed(0)}px, ${((1 - vE.y) / 2 * innerHeight).toFixed(0)}px)`; }
}
function komunikat(a, b = '') { const e = $('#kom'); e.innerHTML = `<b>${bez(a)}</b> ${bez(b)}`; e.classList.add('jest'); clearTimeout(kominT); kominT = setTimeout(() => e.classList.remove('jest'), 2600); brudne = true; panelStan(); }
// ---------------------------------------------------------------- panel Smart Home (jak HA1): sceny, obwody pokoju, osłony, czujniki
let panP = '', panO = '';
function panel(on = $('#smart').hidden) { $('#smart').hidden = !on; $('#shb').setAttribute('aria-pressed', on); if (on) { panP = ''; if (pokB && D.pokoje.some(p => p.id === pokB.id)) $('#shp').value = pokB.id; panelRys(); ukryjInfo(); } }
function panelRys() {
  const id = $('#shp').value, T = $('#shl'); panP = id; T.replaceChildren();
  for (const [k, o] of Object.entries(SH.OB)) if (o.pok === id) { const w = el('div', 'ob', `<button data-ob="${k}"></button><span>${bez(o.n)}<small>${bez(k)}</small></span><output></output>${o.sc ? `<input type="range" min="0" max="100" step="5" data-sc="${k}" aria-label="${bez(o.n)}, poziom">` : ''}`); T.append(w); w.firstChild.onclick = () => SH.wykonaj({ n: o.n, tog: [k] }); if (o.sc) w.lastChild.oninput = e => { SH.ustaw(k, +e.target.value); panelStan(); }; }
  const O = $('#sho'); O.replaceChildren(); for (const [k, o] of Object.entries(SH.osl)) if (o.pok === id || id === '1.11' && o.pok === '1.10') { const w = el('div', 'ob', `<span>${bez(o.n)}<small>${bez(k)}</small></span><button>Otwórz</button><button>Zamknij</button>${o.t === 'zaluzja' ? '<button>Lamele</button>' : ''}`), [, a, b, c] = w.children; a.onclick = () => SH.wykonaj({ n: o.n, osl: [k], kier: 1 }); b.onclick = () => SH.wykonaj({ n: o.n, osl: [k], kier: -1 }); if (c) c.onclick = () => SH.wykonaj({ n: 'Lamele', lamele: [k] }); O.append(w); }
  $('#shoN').hidden = !O.children.length; panelStan();
}
function panelStan() { if ($('#smart').hidden) return; for (const b of document.querySelectorAll('[data-ob]')) { const k = b.dataset.ob, p = Math.round(SH.poziom(k)); b.setAttribute('aria-pressed', p > 0); b.textContent = p > 0 ? 'Wł.' : 'Wył.'; b.parentElement.querySelector('output').textContent = SH.OB[k].sc && p ? p + '%' : ''; const s = b.parentElement.querySelector('input'); if (s && document.activeElement !== s) s.value = p; } }
function panelUi() {
  $('#shb').onclick = () => panel(); $('#shx').onclick = () => panel(false);
  for (const [t, f] of [['Parter', p => p.id[0] === '1'], ['Poddasze', p => p.id[0] === '2']]) { const g = el('optgroup'); g.label = t; D.pokoje.filter(f).forEach(p => g.append(new Option(`${p.id} ${NAZ[p.id] ?? p.n}`, p.id))); $('#shp').append(g); }
  $('#shp').value = '1.09'; $('#shp').onchange = e => { panelRys(); e.target.blur(); };
  for (const [n, s] of Object.entries(SH.SM.sceny)) if (!s.ukryta) { const b = el('button', '', bez(n)); b.onclick = () => { SH.scena(n); panelStan(); }; $('#shs').append(b); }
  $('#shc').onchange = e => { SH.wlaczObecnosc(e.target.checked); panelStan(); brudne = true; };
  $('#shr').onclick = () => { SH.reset(); komunikat('Światło i osłony', 'z powrotem w trybie automatycznym'); };
}
function gdzie() {
  const p = D.pokoje.find(q => +(q.id[0] === '2') === H.k && H.x > q.b[0] - .1 && H.x < q.b[2] + .1 && H.y > q.b[1] - .1 && H.y < q.b[3] + .1 && Math.abs(H.h - (H.k ? ZP : 0)) < .1 && wPoly(q.obrys, H.x, H.y));
  return p ? `${p.id} ${NAZ[p.id] ?? p.n}, ${String(p.a).replace('.', ',')} m²` : H.h > .1 && H.h < 3.2 ? 'Schody' : D.ogrod.taras.some(t => wPoly(t, H.x, H.y)) ? 'Taras' : H.x > 0 && H.x < 17.9 && H.y < 0 && H.y > -13.4 ? 'Dom' : 'Ogród';
}
function wPoly(P, x, y) { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; }

function wejscie() {
  const c = renderer.domElement; let d = null; const eu = new THREE.Euler(0, 0, 0, 'YXZ');
  const obrot = (dx, dy, s = .0032) => { eu.setFromQuaternion(cam.quaternion); eu.y -= dx * s; eu.x = clamp(eu.x - dy * s, -1.5, 1.5); eu.z = 0; cam.quaternion.setFromEuler(eu); brudne = true; };
  c.addEventListener('pointerdown', e => { d = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, id: e.pointerId, t: performance.now() }; { const q = lock.isLocked ? podKlawisz(0, 0) : podKlawisz(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); if (q && e.button === 0) { SH.wcisnij(q); SH.zaznacz(q); d.kl = true; brudne = true; } } if (stan.tryb === 'spacer' && !lock.isLocked) c.setPointerCapture(e.pointerId); });
  c.addEventListener('pointermove', e => { mysz.x = e.clientX / innerWidth * 2 - 1; mysz.y = 1 - e.clientY / innerHeight * 2; mysz.jest = e.pointerType !== 'touch'; if (d?.kl) { if (Math.hypot(e.clientX - d.x0, e.clientY - d.y0) > 14 && !lock.isLocked) { SH.anuluj(); d.kl = false; } else return; } if (stan.tryb === 'spacer' && !lock.isLocked && d?.id === e.pointerId) { obrot(d.x - e.clientX, d.y - e.clientY, e.pointerType === 'touch' ? .005 : .0032); d.x = e.clientX; d.y = e.clientY; } });
  c.addEventListener('pointercancel', () => { SH.anuluj(); d = null; });
  c.addEventListener('pointerup', e => { if (d?.kl) { SH.pusc(); d = null; brudne = true; return; } if (d && Math.hypot(e.clientX - d.x0, e.clientY - d.y0) < 6 && performance.now() - d.t < 500) { if (lock.isLocked) wskaz(0, 0); else wskaz(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); } d = null; });
  c.addEventListener('dblclick', () => { if (!SH.wcisniety() && !podKlawisz(mysz.x, mysz.y) && stan.tryb === 'spacer' && !dotyk) try { lock.lock(); } catch { /* podgląd bez blokady kursora: obrót przeciąganiem */ } });
  $('#mysz').onclick = () => { try { lock.lock(); } catch { /* j.w. */ } $('#mysz').blur(); };
  lock.addEventListener('lock', () => document.body.classList.add('lock')); lock.addEventListener('unlock', () => document.body.classList.remove('lock')); lock.addEventListener('change', () => { brudne = true; });
  addEventListener('keydown', e => { if (e.target.matches('select, input[type=range]') && !/^Key/.test(e.code)) return; if (/^(Key[WSADE]|Arrow|Shift)/.test(e.code)) { klaw.add(e.code); if (e.code.startsWith('Arrow')) e.preventDefault(); if (e.code === 'KeyE' && !e.repeat) { const q = podKlawisz(0, 0); if (q) SH.wcisnij(q); else wskaz(0, 0); } } if (e.code === 'Escape') ukryjInfo(); });
  addEventListener('keyup', e => { klaw.delete(e.code); if (e.code === 'KeyE') SH.pusc(); }); addEventListener('blur', () => klaw.clear());
  const J = $('#joy'), g = J.firstElementChild; let id = null;
  const ruch = e => { const r = J.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } joy.x = x; joy.y = y; g.style.transform = `translate(${x * R * .6}px,${y * R * .6}px)`; };
  J.onpointerdown = e => { id = e.pointerId; J.setPointerCapture(id); ruch(e); }; J.onpointermove = e => id === e.pointerId && ruch(e); J.onpointerup = J.onpointercancel = () => { id = null; joy.x = joy.y = 0; g.style.transform = ''; };
  addEventListener('resize', rozmiar);
}
let skala = 1, stopien = 0, wolno = 0;
const ustawRury = () => { U.uPO.value = 1; U.uPP.value = stan.kolRur ? 1 : 0; brudne = true; };
function dobierz() { const g = renderer.getContext(), x = g.getExtension('WEBGL_debug_renderer_info'), n = x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : ''; stan.gpu = n; return dotyk ? 0 : /nvidia|geforce|rtx|gtx|radeon (rx|pro)|apple m\d|arc/i.test(n) ? 2 : 1; }
function rozmiar() { const w = innerWidth, h = innerHeight; renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * skala); renderer.setSize(w, h); post.rozmiar(w, h, renderer.getPixelRatio()); cam.aspect = w / h; cam.updateProjectionMatrix(); brudne = true; }

let t0 = 0, licz = 0, suma = 0, ostG = '';
function klatka(t) {
  const dtS = Math.min(.5, (t - t0) / 1000 || .016), dt = Math.min(.05, dtS); t0 = t;
  if (czasB) { czasB = false; ustawCzas(); }
  if (poziomy(SH.krok(dt, stan.tryb === 'spacer' ? pokB?.id ?? (ostG === 'Schody' ? 'schody' : null) : null))) brudne = true; celownik();
  if (envT > 0 && (envT -= dt) <= 0) { nieb.otoczenie(); brudne = true; }
  let rusz = brudne; brudne = false;
  if (stan.tryb === 'spacer' && H) {
    const f = (klaw.has('KeyW') || klaw.has('ArrowUp') ? 1 : 0) - (klaw.has('KeyS') || klaw.has('ArrowDown') ? 1 : 0) - joy.y, b = (klaw.has('KeyD') || klaw.has('ArrowRight') ? 1 : 0) - (klaw.has('KeyA') || klaw.has('ArrowLeft') ? 1 : 0) + joy.x;
    const k = cam.getWorldDirection(V3(0, 0, 0)); k.y = 0; k.normalize(); const v = klaw.has('ShiftLeft') || klaw.has('ShiftRight') ? 3.6 : 1.9, l = Math.max(1, Math.hypot(f, b));
    const cel = V3((k.x * f - k.z * b) / l * v, 0, (k.z * f + k.x * b) / l * v);
    pred.lerp(cel, 1 - Math.exp(-dt * 11));
    if (pred.lengthSq() > 1e-4) { krok(pred.x * dt, -pred.z * dt); rusz = true; }
    const y = H.h + oczy(H.x, H.y, H.h), s = cam.position.y + (y - cam.position.y) * (1 - Math.exp(-dt * 12));
    if (Math.abs(s - cam.position.y) > 1e-4) rusz = true;
    cam.position.set(H.x, Math.abs(y - s) < 1e-3 ? y : s, -H.y);
    for (const q of drzwi) if (ruchDrzwi(q, dt)) rusz = true;
    if (rusz) { const n = gdzie(); if (n !== ostG) { $('#gdzie').textContent = ostG = n; } if (!$('#smart').hidden && pokB && pokB.id !== panP && pokB.id !== panO) { panO = pokB.id; $('#shp').value = pokB.id; panelRys(); } }
  } else {
    if (lot) { lot.s = Math.min(1, lot.s + dt * .9); const e = lot.s * lot.s * (3 - 2 * lot.s); cam.position.lerpVectors(lot.p0, lot.p1, e); orbit.target.lerpVectors(lot.t0, lot.t1, e); if (lot.s === 1) lot = null; rusz = true; }
    if (orbit.update()) rusz = true;
  }
  pakiety(); if (mapy()) rusz = true; const p = wPokoju(); if (p !== pokB) { ustawPokoj(p); rusz = true; }
  if (strefaB && !pokOdbOk && envT <= 0 && (pokCzas += dt) > .1) { zdejmijOdbicie(); rusz = true; }
  const wnC = stan.tryb === 'spacer' && wDomu(cam.position); nieb.zakresCienia(wnC);
  const ce = celEksp(); if (Math.abs(ce - eksp) > ce * .012) { eksp += (ce - eksp) * (1 - Math.exp(-dt * 2.5)); rusz = true; } else eksp = ce;
  if (!rusz) { licz = 0; suma = 0; return; }
  renderer.toneMappingExposure = eksp; U.uEk.value = eksp;
  { const wn = wDomu(cam.position), z = (wn ? clamp(1.5 * Math.pow(Math.max(Ezew, 1e-4), -.52), .3, 3.6) : ce) / eksp; U.uOkno.value = stan.tryb === 'spacer' ? clamp(Math.pow(z, .6), .1, 1) : 1; U.uSzN.value = wn ? 1 + .8 * ciemno : 1; }
  wybierzLampy(); { const pol = Math.atan(Math.tan(cam.fov * Math.PI / 360) * cam.aspect); cam.getWorldDirection(KIER); RUN.ustaw(cam.position, stan.jakosc, KIER, pol); FL.ustaw(cam.position, stan.jakosc, KIER, pol); }
  post.rysuj(stan.ao && !(stan.jakosc === 1 && stopien), eksp, stan.tryb === 'spacer' && wDomu(cam.position));
  plan.rys(); rysEtyk();
  suma += dtS;
  if (++licz >= 45 && !stan.zamroz) {                                                // utrzymanie płynności: MSAA → transmisja szkła → rozdzielczość → niższy poziom
    const s = suma / 45; stan.fps = 1 / s; wolno = s > 1 / 54 ? wolno + 1 : 0;
    if (wolno >= 2) {
      wolno = 0;
      if (stan.jakosc === 2 && stopien < 2) { stopien++; post.msaa(stopien === 1 ? 2 : 0); }
      else if (stan.jakosc === 1 && !stopien) { stopien = 1; post.msaa(0); }                          // najpierw bez cieniowania kontaktowego i wygładzania
      else if (skala > (stan.jakosc ? .72 : .6)) { skala *= .87; rozmiar(); }
      else if (s > 1 / 32 && stan.jakAuto && stan.jakosc) jakosc(stan.jakosc - 1);
    }
    licz = suma = 0;
  }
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
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
  scene = new THREE.Scene(); scene.fog = new THREE.Fog('#cfd8dc', 60, 230);
  cam = new THREE.PerspectiveCamera(42, 1, .3, 620);
  orbit = new OrbitControls(cam, renderer.domElement); Object.assign(orbit, { enableDamping: true, dampingFactor: .08, maxDistance: 70, minDistance: 1.5, maxPolarAngle: 1.75, zoomToCursor: true });
  lock = new PointerLockControls(cam, renderer.domElement);
  D = await dane('dj', true); await MeshoptDecoder.ready;
  D.H = new Int16Array((await dane('dh')).buffer);
  await postep('Bryła domu i wyposażenie', .3);
  bryly(await dane('db')); wstepna();
  await postep('Modele i tekstury', .4); const MO = await laduj(renderer, D.lm, new Set(Object.keys(OKNO_PAKU))); SKL = MO.skl; modele(MO);
  SH = smart(D.smart, { D, stan, scene, cam, drzwi, partie, glebia, wPoly, komunikat, panel, odswiez: () => { brudne = true; } });
  await postep('Instalacje', .6); instalacje();
  await postep('Ogród', .7); ROS = FL = flora(MO.W.rosliny, D.ogrod); FL.wiek(stan.wiek); RUN = runo(D.ogrod); scene.add(ROS.grupa, RUN.grupa); { const d = new THREE.Mesh(new THREE.RingGeometry(90, 700, 64, 1), podepnij(new THREE.MeshPhysicalMaterial({ color: '#76854a', roughness: 1 }))); d.rotation.x = -Math.PI / 2; d.position.set(8.5, -1.12, 12); d.raycast = () => {}; ROS.grupa.add(d); } lampy();
  // gres 120×60 na ścianach łazienek wg pokoj.yaml: 1.05 do sufitu GK +2,66, 1.08 do +1,20
  [['1.05', 2.66], ['1.08', 1.2]].forEach(([id, h], i) => { const b = D.pokoje.find(p => p.id === id).b; U.uK0.value[i].set(b[0], -.05, -b[3]); U.uK1.value[i].set(b[2], h, -b[1]); });
  await postep('Materiały', .78); await teksturyGotowe($('#jw').textContent);
  await postep('Światło', .9); nieb = niebo(scene, renderer); glob = globalne(D.gi, await dane('dg'), (x, y, z) => D.pokoje.findIndex(p => y > p.z[0] - .3 && y < p.z[1] + .35 && x > p.b[0] - .12 && x < p.b[2] + .12 && -z > p.b[1] - .12 && -z < p.b[3] + .12 && (wPoly(p.obrys, x, -z) || !D.pokoje.some(q => q !== p && y > q.z[0] - .3 && y < q.z[1] + .35 && wPoly(q.obrys, x, -z)))), D.pokoje.map(p => BEZ_OKIEN.has(p.id))); post = postproces(renderer, scene, cam); ustawPokoj(null);
  ustawRury(); jakosc(dobierz());
  ui(); wejscie(); opisy(); tryb('orbit', false); kadr('caly', true); orbit.update(); eksp = celEksp();
  await postep('Przygotowanie materiałów w karcie graficznej', .95);
  renderer.setRenderTarget(post.ao.beautyRenderTarget); const kompil = renderer.compileAsync(scene, cam); renderer.setRenderTarget(null); await kompil;
  renderer.setAnimationLoop(klatka);
  window.SPACER = { czasy, glebia, mats, async fps(n = 40) { renderer.setAnimationLoop(null); const px = new Uint8Array(4), g = renderer.getContext(); let t = 0; for (let i = 0; i < n + 5; i++) { if (i === 5) t = performance.now(); brudne = true; const q0 = performance.now(); klatka(performance.now()); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px); (stan.lista ??= []).push(Math.round(performance.now() - q0)); if (i % 8 === 7) await 0; } t = (performance.now() - t) / n; renderer.setAnimationLoop(klatka); return Math.round(1e4 / t) / 10; }, jakosc, U, nieb, post, get eksp() { return eksp; }, get miara() { const w = wDomu(cam.position); return { w, E: w ? jasnoscKadru() : Ezew, Ezew, lo: pokB ? SH.F[pokB.id] : swieci(), ciemno, zl: ostN.zl, a: ostN.a, cel: celEksp(), niebo: ostN.niebo, wn: pokB && SH.niebo(pokB.id), okno: U.uOkno.value }; }, get plynnosc() { return { stopien, skala, jakosc: stan.jakosc, fps: stan.fps }; }, get pokoj() { return pokB?.id; }, stan, skocz, tryb, kadr, idz, SH, SKL, podKlawisz, get mysz() { return mysz; }, widocznosc, ustawCzas, przezroczyste, wskaz, klaw, cam, orbit, renderer, scene, drzwi, D, wys, get H() { return H; }, odswiez() { brudne = true; } };
  await postep('Gotowe', 1); $('#lad').classList.add('koniec'); document.body.classList.add('gotowe');
}
start().catch(e => { console.error(e); $('#ladT').textContent = 'Nie udało się uruchomić widoku 3D: ' + e.message + '. Potrzebna jest aktualna przeglądarka z WebGL 2.'; });
