// Modele z Blendera (GLB: KTX2 + meshopt) i ich mapy światła. Paczki leżą w folderze dane/ jako .js z base64: plik otwarty z dysku nie może użyć fetch.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'meshoptimizer';
import { podepnij } from './swiatlo.js';
import { skladanie } from './obwody.js';

const skrypt = n => new Promise((ok, zle) => { const s = document.createElement('script'); s.src = `dane/${n}.js`; s.onload = () => { s.remove(); ok(); }; s.onerror = () => zle(new Error(`brak pliku dane/${n}.js (folder „dane” musi leżeć obok pliku HTML)`)); document.head.append(s); });
const bajty = async n => { await skrypt(n); const s = window.PACZKI[n]; delete window.PACZKI[n]; const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u[0] === 31 && u[1] === 139 ? new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()) : u; };
let lad = null;
export async function laduj(renderer, lm, zOslonami) {
  const [js, wasm] = await Promise.all([bajty('basis_js'), bajty('basis_wasm')]);
  THREE.Cache.enabled = true; THREE.Cache.add('file:basis/basis_transcoder.js', new TextDecoder().decode(js)); THREE.Cache.add('file:basis/basis_transcoder.wasm', wasm.buffer);
  const k = new KTX2Loader().setTranscoderPath('basis/').detectSupport(renderer); await k.init(); THREE.Cache.enabled = false;
  lad = new GLTFLoader().setKTX2Loader(k).setMeshoptDecoder(MeshoptDecoder);
  const tb = await bajty('tekstury'), gl = new DataView(tb.buffer).getUint32(0, true), sp = JSON.parse(new TextDecoder().decode(tb.subarray(4, 4 + gl))), TX = {};
  const wspolna = h => TX[h] ??= new Promise((ok, zle) => { const [p, d] = sp[h], b = tb.slice(4 + gl + p, 4 + gl + p + d).buffer; k.parse(b, t => { t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; ok(t); }, zle); });
  lad.register(parser => ({ name: 'wspolne', loadTexture(i) { const h = parser.json.images[parser.json.textures[i].source ?? -1]?.extras?.wsp; return h ? wspolna(h) : null; } }));
  const an = Math.min(8, renderer.capabilities.getMaxAnisotropy()), W = {};
  await Promise.all([...Object.keys(lm), 'rosliny'].map(async n => { W[n] = (await lad.parseAsync((await bajty(n)).buffer, '')).scene; W[n].updateMatrixWorld(true); W[n].traverse(o => { if (o.isMesh) for (const t of [o.material.map, o.material.normalMap, o.material.roughnessMap]) if (t) t.anisotropy = an; }); }));
  const L = {}, skl = skladanie(renderer);
  for (const n of Object.keys(lm)) { const p = await skl.dodaj(n, await bajty('lm_' + n), lm[n], zOslonami.has(n)); L[n] = { t: p.rt.texture, m: p.m }; }
  k.dispose(); return { W, L, skl };
}

// Materiał GLB → materiał aplikacji (światło pieczone, lampy, X-Ray); osobny egzemplarz na warstwę i mapę światła
export function materialGlb(m, w, lm) {
  const u = m.userData, k = new THREE.MeshPhysicalMaterial({ color: m.color, map: m.map, normalMap: m.normalMap, roughnessMap: m.roughnessMap, metalnessMap: m.metalness > 0 && m.roughnessMap ? m.metalnessMap : null, roughness: m.roughness, metalness: m.metalness, side: u.wl === 'uv' || m.side === THREE.DoubleSide ? THREE.DoubleSide : THREE.FrontSide });
  k.name = m.name; if (m.normalMap) k.normalScale.copy(m.normalScale);
  if (u.meszek) { k.sheen = u.meszek * .5; k.sheenRoughness = .7; k.sheenColor = m.color.clone().lerp(new THREE.Color('#fff'), .3); }
  if (/^Dyfuzor LED/.test(m.name)) { k.emissive = new THREE.Color('#ffd9a6'); k.emissiveIntensity = 0; }
  if (u.szklo) { k.transparent = true; k.forceSinglePass = true; k.roughness = .04; k.opacity = u.krycie ?? (k.color.getHSL({}).l > .3 ? .2 : .6); }
  podepnij(k, { gltf: true, lm, szyba: !!u.szklo && u.krycie == null && !/mleczne/.test(m.name), rama: /^(Stolarka|Uszczelka|Ramka)/.test(m.name) });
  k.userData = { baza: 1, kolor: k.color.clone(), w, woda: !!u.szklo, krycie: u.szklo ? k.opacity : null }; return k;
}

// Rośliny: warianty, modele z kilku lat i trzy poziomy szczegółu; sztuki trafiają do poziomu wg odległości od kamery. og.dodatki: żywopłot, warzywa, pas drzew.
export function flora(sc, og) {
  const grupa = new THREE.Group(), G = {}, mt = podepnij(new THREE.MeshPhysicalMaterial({ color: '#ffffff', vertexColors: true, roughness: .62, specularIntensity: .4, side: THREE.DoubleSide }), { lisc: true, przeswit: true }), M = new THREE.Matrix4(), K = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), S = new THREE.Vector3(), C = new THREE.Color();
  mt.userData = { roslina: 1 };
  const POZ = { ...og.rosliny, ...og.dodatki }, Z = og.gat.Z1, ety = g => og.gat[g]?.pl ?? (g[0] === 'Z' ? Z.pl : g[0] === 'W' ? 'Warzywnik: rośliny poglądowe' : 'Drzewa w tle, poglądowe');
  sc.traverse(o => { if (o.isMesh) { const { gat, war, lod, et } = o.userData, n = POZ[gat]?.length; if (!n) return; o.updateMatrixWorld(true);
    const i = new THREE.InstancedMesh(o.geometry, mt, n); i.count = 0; i.castShadow = gat[0] !== 'F' && (lod < 2 || !/^(T6|T7|W.)$/.test(gat)); i.receiveShadow = gat[0] !== 'F'; i.frustumCulled = false; i.userData = { info: ety(gat), gat, lod }; if (gat[0] === 'F') i.raycast = () => {}; i.setColorAt(0, C.set('#fff')); (((G[gat] ??= {})[et] ??= [])[war] ??= [])[lod] = { i, m: o.matrixWorld.clone() }; grupa.add(i); } });
  const lo = s => { const q = Math.sin(s * 127.1) * 43758.5453; return q - Math.floor(q); }; let rok = '10', ost = null, ostK = null;
  // wymiar w roku r: interpolacja jak e6_ros.size; „0” to pierwsze lato po posadzeniu
  const wym = (w, r) => { const k = [0, 5, 10, 20], j = Math.min(2, k.findIndex((_, i) => i === 3 || r <= k[i + 1])), t = (r - k[j]) / (k[j + 1] - k[j]); return [0, 1].map(i => w[k[j]][i] + (w[k[j + 1]][i] - w[k[j]][i]) * t); };
  return {
    grupa, gat: Object.keys(G),
    wiek(r) { rok = r; ost = null; },
    ustaw(p, q, kier, pol) {
      // pas drzew na horyzoncie: tylko w polu widzenia (nie rzuca cienia, więc reszta nie jest potrzebna)
      if (!ostK || ost?.q !== q || ostK.dot(kier) < .985 || !ost || ost.p.distanceToSquared(p) > .2) {
        ostK = kier.clone(); const kd = Math.hypot(kier.x, kier.z), prog = kd < .6 ? -2 : Math.cos(Math.min(3.1, pol + .3));
        for (const g of ['FL', 'FI', 'FK']) if (G[g]) { const W = G[g][10]; for (const w of W) w[2].i.count = 0;
          POZ[g].forEach((a, j) => { const dx = a[0] - p.x, dz = -a[1] - p.z; if ((dx * kier.x + dz * kier.z) / (Math.hypot(dx, dz) * kd) < prog || q < 2 && j % 5 > q + 1) return;      // słabsza karta: rzadszy pas drzew
             const l = W[j % W.length][2]; P.set(a[0], a[2] - .02, -a[1]); l.i.setMatrixAt(l.i.count, M.compose(P, Q.setFromAxisAngle(Y, a[3]), S.setScalar(a[4])).multiply(K.copy(l.m))); l.i.setColorAt(l.i.count++, C.setRGB(.93 + lo(j + 1) * .14, .93 + lo(j + 2) * .12, .9 + lo(j + 5) * .14)); });
          for (const w of W) { const i = w[2].i; i.visible = i.count > 0; i.instanceMatrix.needsUpdate = i.instanceColor.needsUpdate = true; } }
      }
      if (ost && ost.q === q && ost.rok === rok && ost.p.distanceToSquared(p) < .2) return false;
      ost = { p: p.clone(), q, rok };
      for (const [g, E] of Object.entries(G)) {
        if (g[0] === 'F') continue;
        const lata = Object.keys(E).map(Number).sort((a, b) => a - b), r = +rok || (lata[0] < 1 ? lata[0] : .6), et = r <= 1 ? lata[0] : r >= 20 ? lata.at(-1) : lata.find(l => l >= 10) ?? lata[0], W = E[et];
        for (const e of Object.values(E)) for (const w of e) for (const l of w) if (l) l.i.count = 0;
        const zyw = g === 'ZS' || g === 'ZK', ukryte = zyw && rok === '0' || g === 'ZM' && rok !== '0';
        const wz = og.gat[g]?.wzrost ?? (zyw ? Z.wzrost : null), [h, s] = wz ? wym(wz, r) : [1, 1], [h1, s1] = wz ? wym(wz, et) : [1, 1];
        const d0 = (g[0] === 'Z' ? 5 : g[0] === 'W' ? 4 : 3 + (h > 3 ? 1.1 : 2) * h) * [.35, .7, 1][q], d1 = d0 * (h > 3 ? 3 : 3.2);
        if (!ukryte) POZ[g].forEach((a, j) => {
          const k = zyw ? .99 + lo(j + 3.7) * .02 : .9 + lo(j + 3.7) * .2; P.set(a[0], a[2] - .02, -a[1]); const d = P.distanceTo(p), w = W[j % W.length], l = w[d < d0 ? 0 : d < d1 ? 1 : 2], n = l.i.count++;
          l.i.setMatrixAt(n, M.compose(P, Q.setFromAxisAngle(Y, a[3] ?? lo(j + .3) * 6.283), zyw ? S.set(a[4] ?? 1, h / h1 * k, s / s1) : S.set(s / s1 * k, h / h1 * k, s / s1 * k)).multiply(K.copy(l.m)));
          l.i.setColorAt(n, zyw ? C.setRGB(.97 + lo(j + 1) * .06, .97 + lo(j + 2) * .06, .97) : C.setRGB(.93 + lo(j + 1) * .14, .93 + lo(j + 2) * .12, .9 + lo(j + 5) * .14));
        });
        for (const e of Object.values(E)) for (const w of e) for (const l of w) if (l) { l.i.visible = l.i.count > 0; if (!l.i.visible) continue; l.i.instanceMatrix.needsUpdate = true; if (l.i.instanceColor) l.i.instanceColor.needsUpdate = true; l.i.boundingSphere = null; }
      }
      return true;
    },
  };
}
