// Proceduralne tekstury materiałów (canvas) i opis materiałów: rozmiar kafla w metrach, chropowatość, metaliczność.
import * as THREE from 'three';

let ziarno = 7;
export const los = () => { ziarno = (ziarno * 16807) % 2147483647; return ziarno / 2147483647; };
const S = 512;
function plotno(f, w = S, h = S) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  f(c.getContext('2d', { willReadFrequently: true }), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  return t;
}
const rgb = (c, d = 0) => `rgb(${c.map(v => Math.max(0, Math.min(255, Math.round(v + d)))).join()})`;
function szum(g, w, h, sila, krok = 1) {
  const I = g.getImageData(0, 0, w, h), D = I.data;
  for (let y = 0; y < h; y += krok) for (let x = 0; x < w; x += krok) {
    const d = (los() - .5) * sila;
    for (let j = 0; j < krok; j++) for (let i = 0; i < krok; i++) { const o = ((y + j) % h * w + (x + i) % w) * 4; D[o] += d; D[o + 1] += d; D[o + 2] += d; }
  }
  g.putImageData(I, 0, 0);
}
function plamy(g, w, h, kol, n, r0, r1, alfa) {
  for (let i = 0; i < n; i++) {
    const x = los() * w, y = los() * h, r = r0 + los() * (r1 - r0), k = kol[Math.floor(los() * kol.length)];
    for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) {
      if (x + dx < -r || x + dx > w + r || y + dy < -r || y + dy > h + r) continue;
      const q = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r);
      q.addColorStop(0, `rgba(${k.join()},${alfa})`); q.addColorStop(1, `rgba(${k.join()},0)`);
      g.fillStyle = q; g.fillRect(x + dx - r, y + dy - r, 2 * r, 2 * r);
    }
  }
}
const deski = (baza, n, zm, kontrast, dl = 1) => (g, w, h) => {
  const b = h / n;
  for (let i = 0; i < n; i++) {
    const p = los() * w;
    for (let s = 0; s < dl; s++) {
      const d = (los() - .5) * zm, x0 = p + s * w / dl;
      for (const o of [0, -w]) {
        g.save(); g.beginPath(); g.rect(x0 + o, i * b, w / dl, b); g.clip();
        g.fillStyle = rgb(baza, d); g.fillRect(x0 + o, i * b, w / dl, b);
        const st = ziarno; ziarno = 1000 + i * 91 + s * 17;
        for (let k = 0; k < 34; k++) {
          const y = i * b + los() * b, a = los() * 3 + 1, f = los() * 6;
          g.strokeStyle = `rgba(${los() < .5 ? '40,24,10' : '255,240,214'},${los() * kontrast})`; g.lineWidth = .5 + los() * 1.6;
          g.beginPath();
          for (let x = 0; x <= w / dl; x += 16) g.lineTo(x0 + o + x, y + Math.sin(x / w * 6.283 * 1.5 + f) * a);
          g.stroke();
        }
        ziarno = st;
        g.fillStyle = 'rgba(30,18,8,.55)'; g.fillRect(x0 + o, i * b, 1.4, b);
        g.restore();
      }
    }
    g.fillStyle = 'rgba(30,18,8,.45)'; g.fillRect(0, i * b, w, 1.3);
  }
};
const plytki = (baza, nx, ny, zm, fuga, gr = 3, chmury = .12) => (g, w, h) => {
  g.fillStyle = rgb(fuga); g.fillRect(0, 0, w, h);
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { g.fillStyle = rgb(baza, (los() - .5) * zm); g.fillRect(i * w / nx + gr / 2, j * h / ny + gr / 2, w / nx - gr, h / ny - gr); }
  plamy(g, w, h, [[255, 255, 255], [60, 55, 48]], 60, 20, 90, chmury * .5);
  szum(g, w, h, 9);
};
const sypkie = (baza, kol, n, r, ziar = 26) => (g, w, h) => {
  g.fillStyle = rgb(baza); g.fillRect(0, 0, w, h);
  for (let i = 0; i < n; i++) {
    const x = los() * w, y = los() * h, a = r * (.5 + los()), k = kol[Math.floor(los() * kol.length)], t = los() * 3.14;
    for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) {
      if (x + dx < -a || x + dx > w + a || y + dy < -a || y + dy > h + a) continue;
      g.fillStyle = rgb(k, -38); g.beginPath(); g.ellipse(x + dx + 1, y + dy + 1.4, a, a * .62, t, 0, 6.3); g.fill();
      g.fillStyle = rgb(k, (los() - .5) * ziar); g.beginPath(); g.ellipse(x + dx, y + dy, a, a * .62, t, 0, 6.3); g.fill();
    }
  }
};
const trawa = (kol, plam) => (g, w, h) => {
  g.fillStyle = rgb(kol); g.fillRect(0, 0, w, h);
  plamy(g, w, h, plam, 90, 20, 90, .3);
  g.lineWidth = 1.1;
  for (let i = 0; i < 9000; i++) {
    const x = los() * w, y = los() * h, a = los() * 6.3, l = 4 + los() * 8;
    g.strokeStyle = rgb(kol, (los() - .5) * 62); g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
};
const tynk = (c, s) => (g, w, h) => { g.fillStyle = rgb(c); g.fillRect(0, 0, w, h); szum(g, w, h, s, 2); szum(g, w, h, s * .6); };

// [tekstura, kafel m (x, y), chropowatość, metal, wypukłość]
const D = {
  tynk: [tynk([240, 236, 228], 3), 1.5, 1.5, .93, 0, 0],
  elewacja: [tynk([243, 242, 237], 10), .8, .8, .95, 0, .25],
  beton: [(g, w, h) => { tynk([168, 166, 160], 16)(g, w, h); plamy(g, w, h, [[120, 118, 112], [205, 203, 198]], 40, 20, 80, .16); }, 2, 2, .92, 0, .3],
  dab: [deski([190, 148, 101], 6, 24, .16), 2.2, 1.14, .5, 0, .2],
  panel: [deski([201, 171, 134], 6, 18, .12), 1.9, 1.16, .55, 0, .15],
  gres: [plytki([206, 200, 189], 2, 2, 7, [168, 162, 152]), 1.2, 1.2, .42, 0, .2],
  gres60: [plytki([188, 186, 180], 2, 2, 8, [140, 138, 132]), 1.2, 1.2, .55, 0, .2],
  pu: [tynk([196, 197, 195], 9), 1, 1, .38, 0, 0],
  drewnokon: [deski([205, 170, 118], 2, 10, .16), 2, .5, .8, 0, .2],
  lamele: [deski([170, 118, 70], 2, 16, .22), 1.2, .3, .7, 0, .2],
  drewno: [deski([172, 122, 76], 4, 22, .2), 1.2, .5, .68, 0, .2],
  drewno2: [deski([140, 104, 72], 4, 30, .25), 1.2, .5, .8, 0, .3],
  trawnik: [trawa([92, 124, 52], [[70, 100, 40], [128, 150, 70], [104, 132, 60]]), 2.6, 2.6, 1, 0, .8],
  laka: [trawa([124, 136, 74], [[96, 116, 58], [160, 156, 92], [112, 130, 70]]), 7, 7, 1, 0, .6],
  rozchodnik: [sypkie([96, 112, 62], [[118, 136, 70], [150, 120, 70], [90, 110, 58]], 1500, 7), 1, 1, 1, 0, .6],
  kora: [sypkie([70, 48, 34], [[104, 72, 50], [84, 58, 42], [120, 86, 60], [62, 44, 34]], 1500, 11), .9, .9, 1, 0, 1],
  koraplac: [sypkie([134, 100, 66], [[168, 128, 86], [146, 108, 70], [188, 148, 102]], 1500, 10), .9, .9, 1, 0, .8],
  zwir: [sypkie([150, 145, 136], [[178, 172, 162], [142, 138, 130], [196, 190, 180], [120, 116, 110]], 2300, 7), .7, .7, .95, 0, 1],
  grys: [sypkie([196, 188, 174], [[220, 212, 198], [196, 186, 170], [234, 228, 216]], 2300, 7), .7, .7, .95, 0, 1],
  ziemia: [sypkie([64, 46, 34], [[80, 58, 42], [56, 40, 30]], 1200, 6), .6, .6, 1, 0, .8],
  piasek: [tynk([222, 200, 156], 22), .6, .6, 1, 0, .4],
  asfalt: [tynk([88, 88, 90], 34), 1, 1, .95, 0, .5],
  kostka: [(g, w, h) => { g.fillStyle = 'rgb(58,59,61)'; g.fillRect(0, 0, w, h); for (let j = 0; j < 8; j++) for (let i = -1; i < 4; i++) { g.fillStyle = rgb([98, 99, 102], (los() - .5) * 20); g.fillRect(i * w / 4 + (j % 2) * w / 8 + 2, j * h / 8 + 2, w / 4 - 3, h / 8 - 3); } szum(g, w, h, 18); }, .8, .8, .9, 0, .5],
  plyty: [plytki([176, 175, 171], 1, 2, 8, [96, 95, 92], 4), 1.2, 1.2, .85, 0, .3],
  taras: [plytki([172, 164, 152], 2, 2, 9, [92, 86, 78], 4), 1.2, 1.2, .75, 0, .3],
  bloczek: [(g, w, h) => { g.fillStyle = 'rgb(150,149,146)'; g.fillRect(0, 0, w, h); for (let j = 0; j < 4; j++) { g.fillStyle = rgb([190, 189, 185], (los() - .5) * 8); g.fillRect(0, j * h / 4 + 3, w, h / 4 - 5); } szum(g, w, h, 16); }, .8, .8, .95, 0, .4],
};
let sloje = null;
const PROSTE = {
  blacha: ['#3b4146', .45, .55], papa: ['#55575a', .95, 0], ciemny: ['#33363a', .5, .35], antracyt: ['#3a3d41', .6, .3], antracyt2: ['#474b50', .55, .3],
  bialy: ['#eceae5', .5, 0], stal: ['#b9bcbe', .3, .8], tkanina: ['#a8a39a', .96, 0], tkanina2: ['#8d877c', .96, 0], donica: ['#6b6d6f', .9, 0], corten: ['#8d4b2a', .9, .1],
  zjezdzalnia: ['#5f8f4e', .4, 0], zbiornik: ['#2f6fa8', .5, 0], szambo: ['#8a5a34', .8, 0], drenaz: ['#4d8f9e', .8, 0], niebieski: ['#2b62b0', .6, 0], woda: ['#5fa9b8', .08, 0],
};

export function opisMaterialu(m) {
  if (D[m]) {
    const [f, w, h, r, me, b] = D[m];
    const t = D[m].t ??= plotno(f);
    return { par: { map: t, bumpMap: b ? t : null, bumpScale: b * 2, roughness: r, metalness: me }, kafel: [w, h] };
  }
  if (m === 'szklo') return { par: { color: '#dfeaec', roughness: .03, metalness: 0, transparent: true, opacity: .16, depthWrite: false, side: THREE.DoubleSide }, szklo: true };
  if (PROSTE[m]) return { par: { color: PROSTE[m][0], roughness: PROSTE[m][1], metalness: PROSTE[m][2] } };
  const c = new THREE.Color(m), h = c.getHSL({});
  const metal = h.s < .06 && h.l > .3 && h.l < .56 ? .5 : 0;
  if (h.h > .055 && h.h < .115 && h.s > .24 && h.l > .22 && h.l < .72) {              // odcienie drewna: wspólny rysunek słojów barwiony kolorem elementu
    sloje ??= plotno(deski([246, 244, 240], 2, 10, .13));
    return { par: { color: c, map: sloje, roughness: .58, metalness: 0 }, kafel: [1.6, .8] };
  }
  return { par: { color: c, roughness: metal ? .35 : h.l < .1 ? .35 : .62, metalness: metal }, lampa: m === '#fff2dc' };
}

export function lisc(kol, typ) {                       // karta liści z przezroczystością
  return plotno((g, w, h) => {
    g.clearRect(0, 0, w, h);
    const n = typ === 'igly' ? 90 : typ === 'drobne' ? 95 : 46;
    for (let i = 0; i < n; i++) {
      const a = los() * 6.283, r = Math.sqrt(los()) * w * .4, x = w / 2 + Math.cos(a) * r, y = h / 2 + Math.sin(a) * r, t = los() * 6.283;
      g.save(); g.translate(x, y); g.rotate(t);
      const k = rgb(kol, (los() - .5) * 60);
      if (typ === 'igly') { g.strokeStyle = k; g.lineWidth = 3; g.beginPath(); for (let q = -4; q <= 4; q++) { g.moveTo(0, 0); g.lineTo(q * 6, -44 + Math.abs(q) * 5); } g.stroke(); }
      else { const l = typ === 'drobne' ? 15 : 27; g.fillStyle = k; g.beginPath(); g.moveTo(0, -l); g.quadraticCurveTo(l * .75, -l * .1, 0, l); g.quadraticCurveTo(-l * .75, -l * .1, 0, -l); g.fill(); g.strokeStyle = 'rgba(255,255,220,.18)'; g.lineWidth = 1; g.beginPath(); g.moveTo(0, -l); g.lineTo(0, l); g.stroke(); }
      g.restore();
    }
  }, 256, 256);
}
