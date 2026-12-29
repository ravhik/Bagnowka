// Surowe GLB z Blendera → GLB do przeglądarki: tekstury KTX2, siatki skwantowane i skompresowane (EXT_meshopt_compression).
// Obok GLB powstaje ta sama treść jako .js (base64), bo z pliku file:// przeglądarka nie pozwala wczytać danych przez fetch.
import fs from 'node:fs';
import os from 'node:os';
import { gzipSync } from 'node:zlib';
import { createHash } from 'node:crypto';
import { Worker } from 'node:worker_threads';
import { fileURLToPath } from 'node:url';
import { NodeIO, Logger } from '@gltf-transform/core';
import { ALL_EXTENSIONS, KHRTextureBasisu, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, quantize } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';

const B = new URL('../../_build/spacer3d/', import.meta.url), CEL = process.env.SPACER_CEL ? new URL(`${process.env.SPACER_CEL}/dane/`, B) : new URL('../../../02_Kondygnacje/Spacer_3D/dane/', import.meta.url), LMK = (process.env.SPACER_LM ?? 'lm') + '/', KES = new URL('ktx/', B);
const GLB = process.env.SPACER_CEL ? CEL : new URL('../../biblioteka/spacer3d/glb/', import.meta.url);        // GLB do innych programów; spacer czyta tylko .js
fs.mkdirSync(GLB, { recursive: true }); fs.mkdirSync(CEL, { recursive: true }); fs.mkdirSync(KES, { recursive: true });
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
export const wJs = (nazwa, bajty) => fs.writeFileSync(new URL(nazwa + '.js', CEL), `(window.PACZKI??={})[${JSON.stringify(nazwa)}]="${gzipSync(bajty, { level: 9 }).toString('base64')}";`);
const N = [...Object.keys(JSON.parse(fs.readFileSync(new URL(LMK + 'lm.json', B)))), 'rosliny'];                 // zawsze komplet: tekstury wspólne wynikają z porównania wszystkich paczek
// barwy z drobnym rysunkiem w 2K, reszta 1K
const bok = (n, r) => /podloga|kora|gres|stolarka|lamela|druki/.test(n) && r !== 'orm' ? 2048 : 1024;
const dok = {}, zad = new Map();
for (const n of N) {
  const d = dok[n] = (await io.read(fileURLToPath(new URL(`glb/${n}.glb`, B)))).setLogger(new Logger(Logger.Verbosity.ERROR));
  await d.transform(dedup({ propertyTypes: ['Texture', 'Material', 'Accessor'] }), prune({ keepExtras: true, keepAttributes: true }));
  for (const m of d.getRoot().listMaterials()) for (const [t, r] of [[m.getBaseColorTexture(), 'kolor'], [m.getNormalTexture(), 'norm'], [m.getMetallicRoughnessTexture(), 'orm']]) {
    if (!t) continue; const b = bok(t.getName() || '', r), h = createHash('md5').update(t.getImage()).update(r + b + 'v2').digest('hex');
    if (!zad.has(h)) { const p = fileURLToPath(new URL(h + '.src', KES)), c = fileURLToPath(new URL(h + '.ktx2', KES)); if (!fs.existsSync(c)) fs.writeFileSync(p, t.getImage()); zad.set(h, { plik: p, cel: c, rodzaj: r, bok: b, n: t.getName() }); }
    t.setExtras({ h }); zad.get(h).w ??= new Set(); zad.get(h).w.add(n);
  }
}
const kol = [...zad.values()].filter(q => !fs.existsSync(q.cel)), t0 = Date.now(); let nast = 0;
await Promise.all(Array.from({ length: Math.min(kol.length, Math.max(2, os.cpus().length - 4)) }, () => new Promise((ok, zle) => {
  const w = new Worker(new URL('./ktx.mjs', import.meta.url)), daj = () => nast < kol.length ? w.postMessage({ i: nast, ...kol[nast++] }) : (w.terminate(), ok());
  w.on('message', daj); w.on('error', zle); daj();
})));
for (const q of kol) fs.rmSync(q.plik);
console.log('KTX2:', zad.size, 'tekstur, nowych', kol.length, ((Date.now() - t0) / 1000).toFixed(1), 's');
// tekstura użyta w więcej niż jednej paczce leży raz w „tekstury.js”; w GLB zostaje po niej zaślepka 1 × 1 z sumą w extras.wsp
const PUSTY = new Uint8Array(Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=', 'base64'));
{
  const W = [...zad].filter(([, q]) => q.w.size > 1), sp = {}, cz = []; let p = 0;
  for (const [h, q] of W) { const b = fs.readFileSync(q.cel); sp[h] = [p, b.length]; cz.push(b); p += b.length; }
  let g = Buffer.from(JSON.stringify(sp)); g = Buffer.concat([g, Buffer.alloc((4 - g.length % 4) % 4, 32)]); const dl = Buffer.alloc(4); dl.writeUInt32LE(g.length);
  wJs('tekstury', Buffer.concat([dl, g, ...cz])); console.log('wspólne tekstury:', W.length, (p / 1e6).toFixed(1), 'MB');
}
for (const n of N) {
  const d = dok[n]; d.createExtension(KHRTextureBasisu).setRequired(true);
  for (const t of d.getRoot().listTextures()) { const { h } = t.getExtras(); if (zad.get(h).w.size > 1) { t.setImage(PUSTY).setMimeType('image/png').setURI('').setExtras({ wsp: h }); continue; } t.setImage(new Uint8Array(fs.readFileSync(zad.get(h).cel))).setMimeType('image/ktx2').setURI('').setExtras({}); }
  const ro = n === 'rosliny'; if (ro) for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) p.setAttribute('TEXCOORD_0', null);
  await d.transform(...(ro ? [prune({ keepExtras: true, keepAttributes: true })] : []), quantize({ quantizePosition: ro ? 13 : 16, quantizeNormal: ro ? 8 : 10, quantizeTexcoord: 16, quantizeColor: 8 }));
  d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  const b = await io.writeBinary(d); fs.writeFileSync(new URL(n + '.glb', GLB), b); wJs(n, b);
  const tx = d.getRoot().listTextures().reduce((s, t) => s + t.getImage().length, 0);
  console.log(n, (b.length / 1e6).toFixed(1), 'MB, w tym tekstury', (tx / 1e6).toFixed(1));
}
for (const [n, f] of [['basis_js', 'basis_transcoder.js'], ['basis_wasm', 'basis_transcoder.wasm']]) wJs(n, fs.readFileSync(new URL('node_modules/three/examples/jsm/libs/basis/' + f, import.meta.url)));
// mapy światła: E/π, zapis pierwiastkowy, WebP
const LM = new URL(LMK, B), maks = {};
if (fs.existsSync(new URL('lm.json', LM))) { const J = JSON.parse(fs.readFileSync(new URL('lm.json', LM))); for (const [k, v] of Object.entries(J)) { maks[k] = v; const cz = [k + '.webp', ...v.ob.map((_, i) => `${k}_ob${i}.webp`)].map(f => fs.readFileSync(new URL(f, LM))); let o = 0; const g = Buffer.from(JSON.stringify(cz.map(b => { const r = [o, b.length]; o += b.length; return r; }))), dl = Buffer.alloc(4); dl.writeUInt32LE(g.length); wJs('lm_' + k, Buffer.concat([dl, g, ...cz])); } }
fs.writeFileSync(new URL('paczki.json', B), JSON.stringify({ lm: maks }));
console.log('mapy światła:', Object.keys(maks).join(', ') || 'brak');
