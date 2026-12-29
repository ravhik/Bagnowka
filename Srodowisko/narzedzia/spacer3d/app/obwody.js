// Mapy światła na karcie graficznej: niebo (RGB) i suma obwodów lamp (A) składane w jedną teksturę pokoju tylko wtedy, gdy zmienia się poziom światła.
import * as THREE from 'three';

const V = 'varying vec2 vU; void main(){ vU = uv; gl_Position = vec4( position.xy, 0., 1. ); }';
const mat = (f, u, o) => new THREE.ShaderMaterial({ vertexShader: V, fragmentShader: 'varying vec2 vU; uniform sampler2D t; uniform float a;\n' + f, uniforms: { t: { value: null }, a: { value: 1 }, ...u }, depthTest: false, depthWrite: false, toneMapped: false, ...o });
const wl = (rgb, a, op = THREE.OneFactor, od = THREE.ZeroFactor) => ({ blending: THREE.CustomBlending, transparent: true, blendSrc: rgb[0], blendDst: rgb[1], blendSrcAlpha: a ? op : THREE.ZeroFactor, blendDstAlpha: a ? od : THREE.OneFactor });

export function skladanie(renderer) {
  const J = THREE.OneFactor, Z = THREE.ZeroFactor;
  const mN = mat('void main(){ gl_FragColor = vec4( texture2D( t, vU ).rgb * a, 0. ); }', {}, wl([J, Z], false)), mS = mat('void main(){ float x = texture2D( t, vU ).r; gl_FragColor = vec4( x * x * x * a ); }', {}, wl([J, J], true, J, J)), mK = mat('void main(){ float z = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( .06711056, .00583715 ) ) ) ) - .5; gl_FragColor = vec4( 0., 0., 0., pow( clamp( texture2D( t, vU ).r * a, 0., 1. ), .33333 ) + z / 255. ); }', {}, wl([Z, J], true));
  const sc = new THREE.Scene(), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mN), k = new THREE.Camera(), sumy = {}, P = {}; q.frustumCulled = false; sc.add(q);
  const obraz = async (b, r) => { const t = new THREE.Texture(await createImageBitmap(new Blob([b], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })); Object.assign(t, { flipY: false, colorSpace: THREE.NoColorSpace, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true }); if (r) t.format = THREE.RedFormat; return t; };
  const rys = (m, t, a, cel) => { q.material = m; m.uniforms.t.value = t; m.uniforms.a.value = a; renderer.setRenderTarget(cel); renderer.render(sc, k); };
  const bez = f => { const ac = renderer.autoClear, tm = renderer.toneMapping, sh = renderer.shadowMap.autoUpdate, rt = renderer.getRenderTarget(); renderer.autoClear = false; renderer.shadowMap.autoUpdate = false; try { f(); } finally { renderer.setRenderTarget(rt); renderer.autoClear = ac; renderer.toneMapping = tm; renderer.shadowMap.autoUpdate = sh; } };
  return {
    P,
    async dodaj(n, bajty, op, oslony) {
      const dl = new DataView(bajty.buffer).getUint32(0, true), sp = JSON.parse(new TextDecoder().decode(bajty.subarray(4, 4 + dl))), cz = sp.map(([o, d]) => bajty.slice(4 + dl + o, 4 + dl + o + d));
      const rt = new THREE.WebGLRenderTarget(op.px, op.px, { depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, colorSpace: THREE.NoColorSpace }), nieb = await obraz(cz[0]);
      const p = P[n] = { n, rt, m: new THREE.Vector3(...op.m), px: op.px, nieb, oslony, sn: 1, byl: null, maks: op.m[1], ob: op.ob.map(([k, mx], i) => ({ k, mx, b: cz[i + 1], t: null })) };
      bez(() => { renderer.setRenderTarget(rt); renderer.setClearColor(0, 0); renderer.clear(); rys(mN, nieb, 1, rt); }); if (!oslony) { nieb.dispose(); p.nieb = null; } return p;
    },
    // poziomy: { obwód: 0…1 }, sn: ile nieba wpada przez osłony; zwraca true, gdy tekstura się zmieniła
    zloz(p, akt, sn) {
      const L = p.ob.filter(o => akt[o.k] > .0005), st = sn.toFixed(3) + L.map(o => o.k + (akt[o.k]).toFixed(3)).join(); if (st === p.byl) return false; p.byl = st;
      for (const o of L) if (!o.t) o.cz ??= obraz(o.b, true).then(t => { o.t = t; o.cz = null; p.byl = null; });         // mapa obwodu dekodowana dopiero przy pierwszym włączeniu
      const got = L.filter(o => o.t);
      p.m.y = Math.max(.01, Math.min(p.maks, got.reduce((a, o) => a + o.mx * akt[o.k], 0)));          // skala do bieżących poziomów: przygaszone sceny mają pełną liczbę stopni jasności
      bez(() => {
        if (p.nieb && Math.abs(sn - p.sn) > .001) { p.sn = sn; rys(mN, p.nieb, Math.sqrt(sn), p.rt); }
        const s = sumy[p.px] ??= new THREE.WebGLRenderTarget(p.px, p.px, { type: THREE.HalfFloatType, format: THREE.RedFormat, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
        renderer.setRenderTarget(s); renderer.setClearColor(0, 0); renderer.clear(); for (const o of got) rys(mS, o.t, o.mx * akt[o.k], s);
        rys(mK, s.texture, 1 / Math.max(1e-6, p.m.y), p.rt);
      });
      return true;
    },
    czeka: p => p.ob.some(o => o.cz),
  };
}
