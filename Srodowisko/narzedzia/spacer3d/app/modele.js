// Modele z Blendera (GLB: KTX2 + meshopt) i ich mapy światła. Paczki leżą w folderze dane/ jako .js z base64: plik otwarty z dysku nie może użyć fetch.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'meshoptimizer';
import { podepnij } from './swiatlo.js';

const skrypt = n => new Promise((ok, zle) => { const s = document.createElement('script'); s.src = `dane/${n}.js`; s.onload = () => { s.remove(); ok(); }; s.onerror = () => zle(new Error(`brak pliku dane/${n}.js (folder „dane” musi leżeć obok pliku HTML)`)); document.head.append(s); });
const bajty = async n => { await skrypt(n); const s = window.PACZKI[n]; delete window.PACZKI[n]; const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
let lad = null;
export async function laduj(renderer, lm) {
  const [js, wasm] = await Promise.all([bajty('basis_js'), bajty('basis_wasm')]);
  THREE.Cache.enabled = true; THREE.Cache.add('file:basis/basis_transcoder.js', new TextDecoder().decode(js)); THREE.Cache.add('file:basis/basis_transcoder.wasm', wasm.buffer);
  const k = new KTX2Loader().setTranscoderPath('basis/').detectSupport(renderer); await k.init(); THREE.Cache.enabled = false;
  lad = new GLTFLoader().setKTX2Loader(k).setMeshoptDecoder(MeshoptDecoder);
  const an = Math.min(8, renderer.capabilities.getMaxAnisotropy()), W = {};
  await Promise.all(['salon', 'zewn', 'rosliny'].map(async n => { W[n] = (await lad.parseAsync((await bajty(n)).buffer, '')).scene; W[n].updateMatrixWorld(true); W[n].traverse(o => { if (o.isMesh) for (const t of [o.material.map, o.material.normalMap, o.material.roughnessMap]) if (t) t.anisotropy = an; }); }));
  const L = {};
  for (const n of Object.keys(lm)) {
    const i = await createImageBitmap(new Blob([await bajty('lm_' + n)], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new THREE.Texture(i);
    Object.assign(t, { flipY: false, colorSpace: THREE.NoColorSpace, generateMipmaps: false, minFilter: THREE.LinearFilter, needsUpdate: true }); L[n] = { t, m: new THREE.Vector3(...lm[n]) };
  }
  k.dispose(); return { W, L };
}

// Materiał GLB → materiał aplikacji (światło pieczone, lampy, X-Ray); osobny egzemplarz na warstwę i mapę światła
export function materialGlb(m, w, lm) {
  const u = m.userData, k = new THREE.MeshPhysicalMaterial({ color: m.color, map: m.map, normalMap: m.normalMap, roughnessMap: m.roughnessMap, metalnessMap: m.metalness > 0 && m.roughnessMap ? m.metalnessMap : null, roughness: m.roughness, metalness: m.metalness, side: u.wl === 'uv' || m.side === THREE.DoubleSide ? THREE.DoubleSide : THREE.FrontSide });
  k.name = m.name; if (m.normalMap) k.normalScale.copy(m.normalScale);
  if (u.meszek) { k.sheen = u.meszek * .5; k.sheenRoughness = .7; k.sheenColor = m.color.clone().lerp(new THREE.Color('#fff'), .3); }
  if (/^Dyfuzor LED/.test(m.name)) { k.emissive = new THREE.Color('#ffd9a6'); k.emissiveIntensity = 0; }
  if (u.szklo) { k.transparent = true; k.roughness = .04; k.opacity = .55; }
  podepnij(k, { gltf: true, lm });
  k.userData = { baza: 1, kolor: k.color.clone(), w, woda: !!u.szklo }; return k;
}

// Rośliny rabaty: warianty i trzy poziomy szczegółu, przydział sztuk do poziomu wg odległości od kamery
export function flora(sc, og, grupa) {
  const G = {}, mt = podepnij(new THREE.MeshPhysicalMaterial({ color: '#ffffff', vertexColors: true, roughness: .58, side: THREE.DoubleSide }), { lisc: true, przeswit: true }), M = new THREE.Matrix4(), K = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), S = new THREE.Vector3(), C = new THREE.Color();
  mt.userData = { roslina: 1 };
  sc.traverse(o => { if (o.isMesh) { const { gat, war, lod } = o.userData, n = og.rosliny[gat]?.length; if (!n) return; o.updateMatrixWorld(true);
    const i = new THREE.InstancedMesh(o.geometry, mt, n); i.count = 0; i.castShadow = lod < 2 || gat !== 'T6'; i.receiveShadow = true; i.frustumCulled = false; i.userData = { info: og.gat[gat].pl, gat, lod }; i.setColorAt(0, C.set('#fff')); (((G[gat] ??= [])[war] ??= [])[lod]) = { i, m: o.matrixWorld.clone() }; grupa.add(i); } });
  const lo = s => { const q = Math.sin(s * 127.1) * 43758.5453; return q - Math.floor(q); }; let rok = '10', ost = null;
  const R = {
    gat: Object.keys(G),
    wiek(r) { rok = r; ost = null; },
    ustaw(p, q) {
      if (ost && ost.q === q && ost.rok === rok && ost.p.distanceToSquared(p) < .2) return false;
      ost = { p: p.clone(), q, rok };
      for (const [g, W] of Object.entries(G)) {
        const [h, s] = og.gat[g].wzrost[rok], [h1, s1] = og.gat[g].wzrost['10'], d0 = (3 + 2.2 * h) * [.35, .7, 1][q], d1 = d0 * 3.2;
        for (const w of W) for (const l of w) l.i.count = 0;
        og.rosliny[g].forEach((a, j) => {
          const k = .9 + lo(j + 3.7) * .2; P.set(a[0], a[2] - .02, -a[1]); const d = P.distanceTo(p), w = W[j % W.length], l = w[d < d0 ? 0 : d < d1 ? 1 : 2], n = l.i.count++;
          l.i.setMatrixAt(n, M.compose(P, Q.setFromAxisAngle(Y, lo(j + .3) * 6.283), S.set(s / s1 * k, h / h1 * k, s / s1 * k)).multiply(K.copy(l.m)));
          l.i.setColorAt(n, C.setRGB(.93 + lo(j + 1) * .14, .93 + lo(j + 2) * .12, .9 + lo(j + 5) * .14));
        });
        for (const w of W) for (const l of w) { l.i.visible = l.i.count > 0; l.i.instanceMatrix.needsUpdate = true; if (l.i.instanceColor) l.i.instanceColor.needsUpdate = true; l.i.boundingSphere = null; }
      }
      return true;
    },
  };
  return R;
}
