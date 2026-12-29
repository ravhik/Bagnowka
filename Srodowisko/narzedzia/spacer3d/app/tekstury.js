// Materiały PBR: przypisanie tekstur z piksele.js, klasy wykończenia i karty liści.
import * as THREE from 'three';
import { D, cl, los, policz } from './piksele.js';
export { los };

const czeka = new Set();
export function mapy(m) {
  const d = D[m];
  if (!d.t) {
    const n = d[1], t = cs => { const t = new THREE.DataTexture(null, n, n, THREE.RGBAFormat); t.colorSpace = cs; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; return t; };
    d.t = [t(THREE.SRGBColorSpace), t(THREE.NoColorSpace)]; czeka.add(m);
  }
  return { map: d.t[0], normalMap: d.t[1] };
}
// liczenie tekstur w kilku wątkach; gdy przeglądarka ich nie pozwoli uruchomić, liczy wątek główny
export async function teksturyGotowe(kod) {
  const L = [...czeka].sort((a, b) => D[b][1] - D[a][1]), wpisz = (m, [A, N]) => [A, N].forEach((d, i) => { const t = D[m].t[i]; t.image.data = d; t.needsUpdate = true; }); czeka.clear();
  try {
    const url = URL.createObjectURL(new Blob([kod], { type: 'text/javascript' })), n = Math.min(L.length, Math.max(2, Math.min(6, (navigator.hardwareConcurrency || 4) - 1)));
    await Promise.all(Array.from({ length: n }, () => new Promise((ok, zle) => { const w = new Worker(url), dalej = () => { const m = L.shift(); if (m) w.postMessage(w.m = m); else { w.terminate(); ok(); } }; w.onmessage = e => { wpisz(w.m, e.data); dalej(); }; w.onerror = e => { if (w.m) L.push(w.m); w.terminate(); zle(e); }; dalej(); })));
    URL.revokeObjectURL(url);
  } catch { for (const m of Object.keys(D)) if (D[m].t && !D[m].t[0].image.data) wpisz(m, policz(m)); }
}
// nazwa: [barwa, chropowatość, metaliczność, tekstura barwiona]
const PROSTE = {
  blacha: ['#3b4146', .42, .35, '_lakier'], papa: ['#55575a', .95, 0], ciemny: ['#33363a', .45, .2, '_lakier'], antracyt: ['#3a3d41', .5, .15, '_lakier'], antracyt2: ['#474b50', .5, .15, '_lakier'],
  bialy: ['#eceae5', .45, 0, '_lakier'], stal: ['#c4c6c8', 1, 1, '_szczotka'], tkanina: ['#b8b2a8', 1, 0, '_tkanina'], tkanina2: ['#9c958a', 1, 0, '_tkanina'], donica: ['#6b6d6f', .85, 0], corten: ['#8d4b2a', .88, .15],
  zjezdzalnia: ['#5f8f4e', .32, 0, '_lakier'], zbiornik: ['#2f6fa8', .4, 0, '_lakier'], szambo: ['#8a5a34', .8, 0], drenaz: ['#4d8f9e', .8, 0], niebieski: ['#2b62b0', .6, 0], woda: ['#3f8f9e', .04, 0],
};
// klasa po znaku ~ (nadaje ją pakuj.mjs): t tkanina, c ceramika, s stal, l lustro, g gres 120×60, a lakier samochodowy
export function opisMaterialu(nazwa) {
  const [m, kl] = nazwa.split('~');
  if (D[m]) return { par: { ...mapy(m), roughness: 1, metalness: 0, ...D[m][3] }, kafel: D[m][2], mak: D[m][4] };
  if (m === 'szklo') return { par: { color: '#f3faf8', roughness: .05, metalness: 0, ior: 1.5, thickness: .1, side: THREE.DoubleSide, depthWrite: false }, szklo: true };
  if (m === 'woda') return { par: { color: '#3f8f9e', roughness: .04, metalness: 0, clearcoat: 1, clearcoatRoughness: .03 } };
  if (PROSTE[m]) { const [c, r, me, t] = PROSTE[m]; return { par: { color: c, roughness: t ? 1 : r, metalness: me, ...(t ? mapy(t) : {}) }, kafel: t && D[t][2] }; }
  const c = new THREE.Color(m), h = c.getHSL({}), z = (t, p = {}) => ({ par: { color: c, ...mapy(t), roughness: 1, metalness: 0, ...p }, kafel: D[t][2], mak: D[t][4] });
  if (/^#(fff2dc|ffe2b2)/.test(m)) return { par: { color: c, roughness: .6, metalness: 0 }, lampa: true };
  if (kl === 'l') return { par: { color: '#eef1f1', roughness: .015, metalness: 1 } };
  if (kl === 'g') return z('_gres');
  if (kl === 's') return z('_szczotka', { metalness: 1 });
  if (h.h > .055 && h.h < .115 && h.s > .24 && h.l > .22 && h.l < .72) return { ...z('_sloje', { clearcoat: .1, clearcoatRoughness: .35 }), pion: true };      // na pionowych płaszczyznach słoje biegną w górę
  if (kl === 't') return z('_tkanina');
  if (kl === 'c') return { par: { color: c, roughness: .18, metalness: 0, clearcoat: .8, clearcoatRoughness: .05 } };
  if (kl === 'a') return z('_lakier', { roughness: .8, metalness: .25, clearcoat: 1, clearcoatRoughness: .04 });
  if (h.s < .06 && h.l > .3 && h.l < .56) return z('_szczotka', { metalness: .85 });
  return h.l < .06 ? { par: { color: c, roughness: .14, metalness: 0 } } : z('_lakier');
}

function plotno(f, w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d', { willReadFrequently: true }), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const rgb = (c, d = 0) => `rgb(${c.map(v => cl(Math.round(v + d), 0, 255)).join()})`;
export function lisc(kol, typ) {                       // karta liści z przezroczystością: każdy liść z nerwem i jaśniejszą połową
  return plotno((g, w, h) => {
    const n = typ === 'igly' ? 90 : typ === 'drobne' ? 100 : 48;
    for (let i = 0; i < n; i++) {
      const a = los() * 6.283, r = Math.sqrt(los()) * w * .4, x = w / 2 + Math.cos(a) * r, y = h / 2 + Math.sin(a) * r, d = -34 * (1 - i / n) + (los() - .5) * 46;
      g.save(); g.translate(x, y); g.rotate(los() * 6.283);
      const kk = [kol[0] + (los() - .4) * 26, kol[1], kol[2]];
      if (typ === 'igly') { g.strokeStyle = rgb(kk, d); g.lineWidth = 3; g.beginPath(); for (let q = -4; q <= 4; q++) { g.moveTo(0, 0); g.lineTo(q * 6, -44 + Math.abs(q) * 5); } g.stroke(); }
      else { const l = typ === 'drobne' ? 15 : 27; for (const s of [1, -1]) { g.fillStyle = rgb(kk, d + s * 7); g.beginPath(); g.moveTo(0, -l); g.quadraticCurveTo(l * .78 * s, -l * .1, 0, l); g.fill(); } g.strokeStyle = 'rgba(240,250,200,.28)'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(0, -l); g.lineTo(0, l); g.stroke(); }
      g.restore();
    }
  }, 256, 256);
}
