// Piksele proceduralnych tekstur PBR (bez three.js, liczone także w wątkach roboczych). Każda tekstura to funkcja piksela,
// która daje barwę, wysokość [mm] i chropowatość; z wysokości powstaje mapa normalnych (R, G), a chropowatość jedzie w kanale B.
let ziarno = 7;
const nas = k => { let q = 17; for (const c of k) q = (q * 131 + c.charCodeAt(0)) % 2147483647; ziarno = q || 1; };
export const los = () => { ziarno = (ziarno * 16807) % 2147483647; return ziarno / 2147483647; };
export const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, gl = (a, b, x) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
const M = 256, MM = M - 1, pam = new Map();
// kafelkowalny szum Perlina (fBm) i Worleya, liczone raz w siatce 256×256 i próbkowane dwuliniowo
function perlin(fr, okt = 4) {
  const k = `p${fr}|${okt}`; if (pam.has(k)) return pam.get(k); nas(k);
  const F = new Float32Array(M * M); let amp = 1, suma = 0;
  for (let o = 0; o < okt && fr <= 128; o++, fr *= 2, amp *= .5) {
    const G = new Float32Array(fr * fr * 2); for (let i = 0; i < G.length; i += 2) { const a = los() * 6.2832; G[i] = Math.cos(a); G[i + 1] = Math.sin(a); }
    suma += amp;
    for (let y = 0; y < M; y++) { const v = y / M * fr, j = v | 0, fv = v - j, sv = fv * fv * fv * (fv * (fv * 6 - 15) + 10), j1 = (j + 1) % fr;
      for (let x = 0; x < M; x++) { const u = x / M * fr, i = u | 0, fu = u - i, su = fu * fu * fu * (fu * (fu * 6 - 15) + 10), i1 = (i + 1) % fr, g = (a, b, dx, dy) => { const q = (b * fr + a) * 2; return G[q] * dx + G[q + 1] * dy; };
        F[y * M + x] += amp * mix(mix(g(i, j, fu, fv), g(i1, j, fu - 1, fv), su), mix(g(i, j1, fu, fv - 1), g(i1, j1, fu - 1, fv - 1), su), sv); } }
  }
  for (let i = 0; i < F.length; i++) F[i] = cl(F[i] / suma * 1.05 + .5);
  pam.set(k, F); return F;
}
function worley(fr) {                                       // zwraca F1, F2−F1 i numer komórki
  const k = `w${fr}`; if (pam.has(k)) return pam.get(k); nas(k);
  const X = [], A = new Float32Array(M * M), B = new Float32Array(M * M), C = new Float32Array(M * M); for (let i = 0; i < fr * fr; i++) X.push([los(), los(), los()]);
  for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) {
    const u = x / M * fr, v = y / M * fr, i = u | 0, j = v | 0; let a = 9, b = 9, id = 0;
    for (let q = -1; q < 2; q++) for (let p = -1; p < 2; p++) { const s = X[(j + q + fr) % fr * fr + (i + p + fr) % fr], dx = i + p + s[0] - u, dy = j + q + s[1] - v, d = dx * dx + dy * dy; if (d < a) { b = a; a = d; id = s[2]; } else if (d < b) b = d; }
    const o = y * M + x; A[o] = Math.sqrt(a); B[o] = Math.sqrt(b) - A[o]; C[o] = id;
  }
  const r = { a: A, b: B, c: C }; pam.set(k, r); return r;
}
const pr = (F, u, v) => { u = (u - Math.floor(u)) * M; v = (v - Math.floor(v)) * M; const i = u | 0, j = v | 0, a = u - i, b = v - j, i1 = i + 1 & MM, j1 = (j + 1 & MM) * M, j0 = (j & MM) * M; return (F[j0 + (i & MM)] * (1 - a) + F[j0 + i1] * a) * (1 - b) + (F[j1 + (i & MM)] * (1 - a) + F[j1 + i1] * a) * b; };
const nn = (F, u, v) => F[((v - Math.floor(v)) * M | 0) * M + ((u - Math.floor(u)) * M | 0)];
const H = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 7.3) * 43758.5453; return x - Math.floor(x); };

function licz(n, kx, ky, f) {
  const A = new Uint8Array(n * n * 4), N = new Uint8Array(n * n * 4), h = new Float32Array(n * n), o = { r: 0, g: 0, b: 0, h: 0, c: .6 };
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const q = y * n + x; f((x + .5) / n, (y + .5) / n, o); A[q * 4] = cl(o.r, 0, 255); A[q * 4 + 1] = cl(o.g, 0, 255); A[q * 4 + 2] = cl(o.b, 0, 255); A[q * 4 + 3] = 255; h[q] = o.h; N[q * 4 + 2] = cl(o.c, .02, 1) * 255; }
  const sx = n / (kx * 2000), sy = n / (ky * 2000), m = n - 1;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const q = y * n + x, a = (h[y * n + (x - 1 & m)] - h[y * n + (x + 1 & m)]) * sx, b = (h[(y - 1 & m) * n + x] - h[(y + 1 & m) * n + x]) * sy, l = 1 / Math.sqrt(a * a + b * b + 1); N[q * 4] = (a * l * .5 + .5) * 255; N[q * 4 + 1] = (b * l * .5 + .5) * 255; N[q * 4 + 3] = 255; }
  return [A, N];
}

// drewno: n desek na kafel; słoje z zaburzonych pierścieni, pory, fazowane krawędzie, zróżnicowany połysk
const drewno = (b, n, { zm = .13, sl = .16, ch = .42, fuga = .9, dl = 1, por = .5, sz = 1 } = {}) => {
  const a = perlin(2, 3), c = perlin(16, 4), d = perlin(64, 2);
  return (u, v, o) => {
    const y = v * n, i = Math.floor(y), fy = y - i, p = H(i, 1), us = (u + p) * dl, s = Math.floor(us) % dl, id = i * 7 + s * 3, fu = us - Math.floor(us), ox = H(id, 2), oy = H(id, 3);
    const fal = pr(a, u + ox, fy * .16 / sz + oy) + (pr(c, u + oy, fy * .1 + ox) - .5) * .02, r = Math.sin((fy * (1.6 + 2.4 * H(id, 5)) / sz + fal * 1.5 + H(id, 4)) * 9.5), wl = pr(d, u * 2 + ox, fy * 1.6 / sz + oy) - .5, gr = pr(c, u + oy, fy * 1.3 / sz + ox) - .5, pory = gl(.63, .78, pr(d, u * 3 + oy, fy * 3.1 / sz + ox));
    const t = 1 + (H(id, 6) - .5) * zm * 2 + r * sl * .5 + wl * sl * 1.1 + gr * sl * 1.2 - pory * .16 * por, w = 1 - .10 * (r * .5 + .5) * sl * 4;
    const br = Math.min(fy, 1 - fy) / n, bk = dl > 0 && fuga ? Math.min(fu, 1 - fu) / dl : 1, j = fuga ? Math.min(br * 900, bk * 1400) : 9, f = gl(0, 2.4, j), k = mix(.34, 1, gl(0, 1.3, j));
    o.r = b[0] * t * k; o.g = b[1] * t * (.985 + w * .015) * k; o.b = b[2] * t * w * k; o.h = f * fuga * .9 + r * .012 - pory * .05 * por + wl * .03; o.c = ch + (H(id, 7) - .5) * .08 - r * .03 + pory * .18 + gr * .12 + (1 - f) * .3;
  };
};
// gres i płyty: spoina, faza, drobne pochylenia płytek, żyłki i chmury, zmienny połysk
const plytki = (b, nx, ny, { fuga = [150, 145, 136], gr = .0035, zm = .03, zyl = .5, ch = .24, faza = 1.1, por = 0 } = {}) => {
  const a = perlin(4, 5), c = perlin(32, 3), d = perlin(8, 4);
  return (u, v, o) => {
    const x = u * nx, y = v * ny, i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, id = i * 5 + j * 11, e = Math.min(Math.min(fx, 1 - fx) / nx, Math.min(fy, 1 - fy) / ny), w = gl(gr * .5, gr * .5 + .0012, e), fz = gl(gr * .5, gr * .5 + .004 * faza, e), ox = H(id, 1), oy = H(id, 2);
    const q = pr(a, u + ox, v + oy), m = Math.abs(pr(d, u * .5 + ox + q * .22, v * .5 + oy) - .5), z = Math.exp(-m * 42) * zyl, s = pr(c, u * 2, v * 2) - .5, t = 1 + (H(id, 3) - .5) * zm * 2 + (q - .5) * .11 - z * .10 + s * .05 * (1 + por * 3);
    for (const [k, l] of [['r', 0], ['g', 1], ['b', 2]]) o[k] = mix(fuga[l] * (1 + s * .3), b[l] * t, w);
    o.h = fz * 1.1 + ((fx - .5) * (H(id, 4) - .5) + (fy - .5) * (H(id, 5) - .5)) * .22 * w + s * (.03 + por * .5) + (1 - w) * s * .5; o.c = mix(.9, ch + s * .14 + (q - .5) * .14 + z * .06, w);
  };
};
// kruszywa i kory: ziarna z szumu Worleya w dwóch skalach
const ziarna = (kol, { fr = 26, wys = 7, sz = 1, ch = .85, tlo = .35 } = {}) => {
  const w = worley(fr), w2 = worley(fr * 2), a = perlin(32, 3), g = perlin(4, 3);
  return (u, v, o) => {
    const vv = v * sz, uu = u + (pr(a, u, v) - .5) * .02, d = pr(w.b, uu, vv), id = nn(w.c, uu, vv), d2 = pr(w2.b, uu, vv), kop = gl(0, .5, d), k = kol[Math.floor(id * 97) % kol.length], s = pr(a, u * 3, v * 3) - .5, t = (tlo + (1 - tlo) * gl(.02, .34, d)) * (.86 + H(id * 1000, 1) * .28) * (1 + s * .22) * (.94 + pr(g, u, v) * .12) * (.92 + .08 * gl(0, .3, d2));
    o.r = k[0] * t; o.g = k[1] * t; o.b = k[2] * t; o.h = kop * wys * (.6 + H(id * 1000, 2) * .7) + s * .6 + gl(0, .3, d2) * .4; o.c = ch - kop * .12 + s * .1;
  };
};
const trawa = (b, z, { pl = 1 } = {}) => { const a = perlin(4, 4), c = perlin(16, 4), d = perlin(64, 2), e = perlin(8, 3); return (u, v, o) => { const p = pr(a, u, v), q = pr(c, u + .3, v), k1 = pr(d, u * 3 + p * .3, v), k2 = pr(d, u, v * 3 + q * .3), l = Math.max(k1, k2), t = .52 + l * .75 + (q - .5) * .35 * pl, s = .5 + (gl(.42, .72, pr(e, u, v)) - .5) * pl; o.r = mix(b[0], z[0], s) * t; o.g = mix(b[1], z[1], s) * t; o.b = mix(b[2], z[2], s) * t; o.h = l * 16 + q * 7 * pl; o.c = .95; }; };
const zatarty = (b, { ziar = .4, fr = 64, sil = .02, ch = .85, chm = .04, wor = 0 } = {}) => { const a = perlin(fr, 3), c = perlin(4, 4), w = wor ? worley(wor) : null; return (u, v, o) => { const s = pr(a, u, v) - .5, m = pr(c, u, v) - .5, g = w ? 1 - gl(.05, .75, pr(w.a, u, v)) : 0, t = 1 + s * sil * 2 + m * chm * 2 + (g - .5) * sil * (w ? 2.2 : 0); o.r = b[0] * t; o.g = b[1] * t; o.b = b[2] * t; o.h = s * ziar + g * ziar * 1.7; o.c = ch + s * .1 - m * .06; }; };
const kostka = () => { const c = perlin(64, 2), g = perlin(4, 3), w = worley(64); return (u, v, o) => { const j = Math.floor(v * 8), y = v * 8 - j, x0 = u * 4 + (j % 2) * .5, i = Math.floor(x0) % 4, x = x0 - Math.floor(x0), id = i * 13 + j * 3, e = Math.min(Math.min(x, 1 - x) * .2, Math.min(y, 1 - y) * .1), f = gl(.0012, .007, e), k = gl(.001, .0024, e), s = pr(c, u, v) - .5, z = nn(w.c, u, v), t = (.84 + H(id, 1) * .32) * (1 + s * .3 + (z - .5) * .14) * (.92 + pr(g, u, v) * .16); o.r = mix(52, 99 * t, k); o.g = mix(50, 100 * t, k); o.b = mix(46, 104 * t, k); o.h = f * 5 + s * .5 + (H(id, 2) - .5) * x; o.c = mix(1, .8 + s * .12, k); }; };
const beton = () => { const a = zatarty([168, 166, 160], { ziar: .3, sil: .05, chm: .13, ch: .82 }), w = worley(16), c = perlin(8, 3); return (u, v, o) => { a(u, v, o); const p = pr(w.a, u, v) < .05 * pr(c, u, v) * 1.7 ? 1 : 0; o.r *= 1 - p * .35; o.g *= 1 - p * .35; o.b *= 1 - p * .35; o.h -= p * 1.6; }; };
const bloczek = () => { const a = zatarty([188, 187, 183], { ziar: .8, sil: .05, chm: .05, ch: .95 }); return (u, v, o) => { a(u, v, o); const y = v * 4 - Math.floor(v * 4), e = gl(.008, .03, Math.min(y, 1 - y)); o.r *= .74 + e * .26; o.g *= .74 + e * .26; o.b *= .74 + e * .26; o.h += e * 3; }; };
const tkanina = () => { const c = perlin(32, 3); return (u, v, o) => { const n = 40, x = u * n * 3.1416, y = v * n * 3.1416, a = Math.abs(Math.sin(x)), b = Math.abs(Math.sin(y)), p = (Math.floor(u * n) + Math.floor(v * n)) & 1, h = p ? a * (.55 + .45 * b) : b * (.55 + .45 * a), s = pr(c, u, v) - .5, t = .72 + h * .3 + s * .22; o.r = o.g = o.b = 235 * t; o.h = h * .35 + s * .2; o.c = .94; }; };
const szczotka = () => { const d = perlin(64, 2), c = perlin(4, 3); return (u, v, o) => { const s = pr(d, u * .25, v * 4) - .5, m = pr(c, u, v) - .5; o.r = o.g = o.b = 246 + s * 12; o.h = s * .01; o.c = .3 + s * .16 + m * .08; }; };
const lakier = () => { const d = perlin(32, 3), c = perlin(4, 4); return (u, v, o) => { const s = pr(d, u, v) - .5, m = pr(c, u, v) - .5; o.r = o.g = o.b = 250 + m * 6; o.h = s * .045; o.c = .46 + m * .14 + s * .08; }; };
const korabrz = () => { const c = perlin(8, 4), d = perlin(32, 3); return (u, v, o) => { const m = pr(d, u * 1, v * 5), k = gl(.66, .74, m) * gl(.4, .6, pr(c, u * 2, v)), s = pr(c, u, v) - .5, z = gl(.72, .82, pr(c, u + .4, v)); const t = 1 + s * .16; o.r = mix(228 * t, 46, Math.max(k, z)); o.g = mix(224 * t, 42, Math.max(k, z)); o.b = mix(212 * t, 38, Math.max(k, z)); o.h = -k * 2 + s * 2 - z * 3; o.c = .72 + k * .2; }; };
const korapien = () => { const w = worley(16), c = perlin(32, 3); return (u, v, o) => { const s = pr(c, u, v) - .5, d = pr(w.b, u * 2 + s * .06, v * .5), g = gl(.02, .3, d), id = nn(w.c, u * 2, v * .5), t = (.4 + g * .6) * (.85 + id * .3) * (1 + s * .35); o.r = 124 * t; o.g = 106 * t; o.b = 88 * t; o.h = g * 9 + s * 3; o.c = .93; }; };

// [generator, px, kafel m, parametry materiału, siła zmienności w skali metrów]
export const D = {
  tynk: [() => zatarty([240, 236, 228], { ziar: .16, fr: 128, sil: .006, chm: .012, ch: .86 }), 512, [.9, .9], {}, .02],
  elewacja: [() => zatarty([243, 242, 237], { ziar: 1.0, sil: .035, wor: 128, ch: .9, chm: .02 }), 1024, [.45, .45], {}, .05],
  beton: [beton, 512, [2, 2], {}, .08],
  dab: [() => drewno([186, 143, 96], 6, { ch: .42 }), 1024, [2.2, 1.14], { clearcoat: .22, clearcoatRoughness: .28 }, .06],
  panel: [() => drewno([200, 169, 131], 6, { zm: .1, sl: .12, ch: .46 }), 1024, [1.9, 1.16], { clearcoat: .15, clearcoatRoughness: .35 }, .05],
  gres: [() => plytki([206, 199, 187], 1, 2, { ch: .2, gr: .002 }), 1024, [1.2, 1.2], {}, .02],
  gres60: [() => plytki([188, 186, 180], 2, 2, { ch: .4, fuga: [132, 130, 124], zyl: .25 }), 1024, [1.2, 1.2], {}, .03],
  pu: [() => zatarty([196, 197, 195], { ziar: .03, sil: .02, chm: .02, ch: .32 }), 512, [1, 1], { clearcoat: .3, clearcoatRoughness: .2 }, .03],
  drewnokon: [() => drewno([205, 170, 118], 2, { zm: .05, ch: .72, sz: .5, fuga: 0 }), 512, [2, .5], {}, .04],
  lamele: [() => drewno([168, 114, 66], 2, { zm: .08, ch: .6, sz: .4, sl: .2, fuga: 0 }), 512, [1.2, .3], {}, .08],
  drewno: [() => drewno([172, 122, 76], 4, { zm: .12, ch: .6, sl: .2, sz: .6 }), 512, [1.2, .5], {}, .08],
  drewno2: [() => drewno([140, 104, 72], 4, { zm: .16, ch: .74, sl: .24, sz: .6, por: 1 }), 512, [1.2, .5], {}, .1],
  trawnik: [() => trawa([80, 98, 44], [95, 111, 52], { pl: .3 }), 1024, [2.6, 2.6], {}, .16],
  laka: [() => trawa([110, 122, 68], [136, 136, 82]), 512, [5, 5], {}, .28],
  rozchodnik: [() => ziarna([[118, 136, 70], [150, 120, 70], [90, 110, 58], [104, 128, 60]], { fr: 42, wys: 9 }), 512, [1, 1], {}, .15],
  kora: [() => ziarna([[104, 72, 50], [84, 58, 42], [120, 86, 60], [66, 47, 36]], { fr: 22, wys: 12, sz: 2 }), 1024, [.9, .9], {}, .12],
  koraplac: [() => ziarna([[168, 128, 86], [146, 108, 70], [188, 148, 102]], { fr: 22, wys: 10, sz: 2 }), 512, [.9, .9], {}, .1],
  zwir: [() => ziarna([[178, 172, 162], [142, 138, 130], [196, 190, 180], [120, 116, 110], [166, 150, 132]], { fr: 24, wys: 12, ch: .8 }), 1024, [.7, .7], {}, .08],
  grys: [() => ziarna([[220, 212, 198], [196, 186, 170], [234, 228, 216], [206, 190, 166]], { fr: 32, wys: 8, ch: .85 }), 1024, [.7, .7], {}, .08],
  ziemia: [() => ziarna([[80, 58, 42], [56, 40, 30], [68, 50, 36]], { fr: 36, wys: 8, ch: 1 }), 512, [.6, .6], {}, .1],
  piasek: [() => zatarty([222, 200, 156], { ziar: 2, sil: .06, chm: .05, ch: .96 }), 512, [.6, .6], {}, .06],
  asfalt: [() => ziarna([[92, 92, 94], [78, 78, 80], [108, 106, 104]], { fr: 80, wys: 2.4, ch: .9, tlo: .7 }), 512, [.8, .8], {}, .12],
  kostka: [kostka, 1024, [.8, .8], {}, .1],
  plyty: [() => plytki([176, 175, 171], 1, 2, { fuga: [92, 90, 86], gr: .006, zyl: .1, ch: .72, por: .7, faza: 1.6 }), 1024, [1.2, 1.2], {}, .06],
  taras: [() => plytki([174, 165, 152], 2, 2, { fuga: [84, 78, 70], gr: .005, zyl: .35, ch: .55, por: .35 }), 1024, [1.2, 1.2], {}, .05],
  bloczek: [bloczek, 512, [.8, .8], {}, .05],
  korabrz: [korabrz, 256, [1, 1], {}, 0], korapien: [korapien, 256, [1, 1], {}, 0],
  // tekstury barwione kolorem elementu
  _gres: [() => plytki([248, 247, 244], 1, 2, { ch: .2, gr: .002, fuga: [206, 202, 194] }), 1024, [1.2, 1.2], {}, .02],
  _sloje: [() => drewno([246, 243, 238], 2, { zm: .05, sl: .10, ch: .46, fuga: 0, sz: .34 }), 1024, [1.6, .8], {}, .03],
  _tkanina: [tkanina, 512, [.16, .16], {}, .04], _szczotka: [szczotka, 256, [.5, .5], {}, 0], _lakier: [lakier, 256, [.7, .7], {}, .015],
};
export const policz = m => licz(D[m][1], ...D[m][2], D[m][0]());
