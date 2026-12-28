// Słońce, niebo, oświetlenie domu i ogrodu. Lampy liczone w shaderze i przycięte do pomieszczenia, żeby nie świeciły przez ściany.
import * as THREE from 'three';

export const MAKS = 24;
export const U = {
  uLP: { value: Array.from({ length: MAKS }, () => new THREE.Vector4()) },
  uLC: { value: Array.from({ length: MAKS }, () => new THREE.Vector3()) },
  uB0: { value: Array.from({ length: MAKS }, () => new THREE.Vector3()) },
  uB1: { value: Array.from({ length: MAKS }, () => new THREE.Vector3()) },
  uN: { value: 0 }, uWn0: { value: new THREE.Vector3() }, uZen: { value: new THREE.Vector3() }, uHor: { value: new THREE.Vector3() }, uZie: { value: new THREE.Vector3() }, uWn: { value: new THREE.Vector3(1, 1, 1) },
};
const PARS = `
varying vec3 vWP;
uniform vec4 uLP[${MAKS}]; uniform vec3 uLC[${MAKS}]; uniform vec3 uB0[${MAKS}]; uniform vec3 uB1[${MAKS}]; uniform int uN; uniform vec3 uWn, uZen, uHor, uZie;
vec3 rozp(float y){ vec3 g = mix(uHor, uZen, .5); g = mix(g, vec3(dot(g, vec3(.25, .6, .15))), .55); return mix(uZie, g, y * .5 + .5); }
bool wPud(vec3 p, vec4 a, vec2 z){ return p.x>a.x && p.x<a.z && -p.z>a.y && -p.z<a.w && p.y>z.x && p.y<z.y; }
bool wDomu(vec3 p){
  vec2 d = vec2(-.12, 3.02), g = vec2(3.02, 7.3);
  if (wPud(p, vec4(.12,-9.95,7.9,-.13), d) || wPud(p, vec4(2.5,-13.32,17.8,-4.68), d) || wPud(p, vec4(13.7,-4.7,17.8,-3.5), d) || wPud(p, vec4(8.98,-17.45,17.8,-13.3), d)) return true;
  if (wPud(p, vec4(2.7,-13.2,17.5,-3.9), g) && p.y < 7.0 - .577*abs(-p.z+8.48)) return true;
  return wPud(p, vec4(9.0,-17.25,17.5,-13.0), g) && p.y < 6.7 - .577*abs(p.x-13.45);
}`;
const KONIEC = `
{
  vec3 wn = inverseTransformDirection( normal, viewMatrix );
  vec3 pp = vWP + wn * .1;
  vec3 rf = inverseTransformDirection( reflect( -geometryViewDir, normal ), viewMatrix );
  vec3 od = rf.y > 0. ? mix(uHor, uZen, pow(rf.y, .48)) : mix(uHor, uZie, min(1., -rf.y * 9.));
  vec3 f0 = material.specularColorBlended; float gr = material.roughness;
  vec3 fr = f0 + (max(vec3(1. - gr), f0) - f0) * pow(1. - saturate(dot(normal, geometryViewDir)), 5.);
  bool dom = wDomu(pp);
  reflectedLight.indirectDiffuse += material.diffuseContribution * (dom ? uWn * (.9 + .1 * wn.y + .05 * wn.x) : rozp(wn.y));
  reflectedLight.indirectSpecular += (dom ? uWn * .55 : mix(od, rozp(rf.y), gr)) * fr * (1. - gr * .5);
  vec3 il = vec3(0.);
  for (int i = 0; i < ${MAKS}; i++) {
    if (i >= uN) break;
    vec3 a = pp - uB0[i], b = uB1[i] - pp;
    if (min(min(a.x,a.y),a.z) < 0. || min(min(b.x,b.y),b.z) < 0.) continue;
    vec3 L = uLP[i].xyz - vWP; float d2 = max(dot(L,L), .06); L *= inversesqrt(d2);
    il += uLC[i] * (max(dot(wn, L), 0.) / (d2 + .25) + uLP[i].w);
  }
  reflectedLight.directDiffuse += il * material.diffuseContribution * RECIPROCAL_PI;
}`;
export function podepnij(m, wiatr = false) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;')
      .replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 q = vec4(transformed, 1.);
      #ifdef USE_INSTANCING
        q = instanceMatrix * q;
      #endif
      vWP = (modelMatrix * q).xyz; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + PARS).replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + KONIEC);
  };
  m.customProgramCacheKey = () => 'dom3d';
  return m;
}

const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
const gl = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export function slonce(h) {                            // 21 czerwca, Białystok 53,13° N; południe słoneczne ok. 12:30
  const lat = .9273, dec = .409, H = (h - 12.5) * Math.PI / 12;
  const al = Math.asin(Math.sin(lat) * Math.sin(dec) + Math.cos(lat) * Math.cos(dec) * Math.cos(H));
  const az = Math.atan2(-Math.cos(dec) * Math.sin(H), Math.sin(dec) * Math.cos(lat) - Math.cos(dec) * Math.sin(lat) * Math.cos(H));
  return { al, az, dir: new THREE.Vector3(Math.cos(al) * Math.sin(az), Math.sin(al), -Math.cos(al) * Math.cos(az)) };
}

export function niebo(scene) {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { zen: { value: new THREE.Vector3() }, hor: { value: new THREE.Vector3() }, zie: { value: new THREE.Vector3() }, sun: { value: new THREE.Vector3(0, 1, 0) }, sc: { value: new THREE.Vector3() }, noc: { value: 0 } },
    vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * vec4(mat3(modelViewMatrix) * position, 1.); gl_Position.z = gl_Position.w * .99999; }',
    fragmentShader: `varying vec3 d; uniform vec3 zen, hor, zie, sun, sc; uniform float noc;
      float h3(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7))) * 43758.5453); }
      float sz(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h3(i.xyy),h3((i+vec2(1,0)).xyy),f.x),mix(h3((i+vec2(0,1)).xyy),h3((i+vec2(1,1)).xyy),f.x),f.y); }
      void main(){ vec3 n = normalize(d); float y = n.y;
        vec3 c = y > 0. ? mix(hor, zen, pow(y, .48)) : hor;
        float s = max(dot(n, sun), 0.);
        if (y > 0.) { vec2 p = n.xz / (y + .16) * 1.5; float f = sz(p)*.5 + sz(p*2.1)*.27 + sz(p*4.3)*.15 + sz(p*9.)*.08; c = mix(c, hor * 1.12 + sc * .06, smoothstep(.52, .86, f) * .6 * smoothstep(0., .2, y)); }
        c += sc * (pow(s, 6.) * .1 + pow(s, 60.) * .22) * step(-.02, y);
        c += sc * smoothstep(.99985, .9999, s) * 30. * step(0., y);
        if (noc > .01 && y > 0.) { vec3 g = floor(n * 210.); c += step(.9975, h3(g)) * h3(g + 3.) * noc * .8 * smoothstep(0., .25, y); }
        gl_FragColor = vec4(c, 1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const kula = new THREE.Mesh(new THREE.SphereGeometry(150, 48, 32), mat);
  kula.frustumCulled = false; kula.renderOrder = -10;
  scene.add(kula);
  const sun = new THREE.DirectionalLight('#fff', 3);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
  Object.assign(sun.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, near: 1, far: 140 });
  sun.shadow.bias = -.00025; sun.shadow.normalBias = .022;
  sun.target.position.set(8.5, 0, 12.5); sun.shadow.autoUpdate = false;
  scene.add(sun, sun.target);
  const u = mat.uniforms;
  return {
    sun, kula,
    ustaw(h) {
      const s = slonce(h), a = s.al * 57.3;
      const dz = gl(-7, 12, a), zl = gl(-5, 3, a) * (1 - gl(9, 26, a)), noc = 1 - gl(-9, 0, a);
      const zen = mix(mix([.006, .011, .03], [.12, .27, .62], dz), [.17, .24, .46], zl * .7);
      const hor = mix(mix([.016, .024, .05], [.60, .73, .90], dz), [1.0, .56, .28], zl * .8);
      u.zen.value.fromArray(zen); u.hor.value.fromArray(hor);
      u.zie.value.fromArray(mix(mix([.006, .009, .012], [.24, .26, .17], dz), [.24, .18, .1], zl * .5));
      u.noc.value = noc; u.sun.value.copy(s.dir);
      const kol = mix([1, .955, .87], [1, .56, .25], Math.min(1, zl * 1.1));
      const ksiezyc = a < -1.5;
      const moc = ksiezyc ? .16 * gl(-1.5, -7, a) : 4.2 * gl(-1.5, 10, a);
      sun.color.setRGB(...(ksiezyc ? [.6, .72, 1] : kol));
      sun.intensity = moc;
      const kier = ksiezyc ? new THREE.Vector3(-.45, .78, .43).normalize() : s.dir;
      sun.position.copy(sun.target.position).addScaledVector(kier, 65);
      u.sc.value.set(...kol).multiplyScalar(gl(-6, 8, a) * 1.0);
      sun.shadow.needsUpdate = true;
      const j = 1 + noc * .7;
      U.uZen.value.fromArray(zen).multiplyScalar(j); U.uHor.value.fromArray(hor).multiplyScalar(j); U.uZie.value.copy(u.zie.value).multiplyScalar(j);
      if (scene.fog) scene.fog.color.setRGB(...hor);
      U.uWn0.value.fromArray(mix(mix([.022, .027, .045], [.66, .635, .60], dz), [.62, .47, .36], zl * .7));
      return { noc, dz, a };
    },
  };
}

// AO w przestrzeni ekranu: normalna z głębi, 14 próbek w promieniu 0,45 m, wygładzenie 4×4 przy składaniu obrazu
export function postproces(renderer) {
  const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 });
  rt.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
  const ao = new THREE.WebGLRenderTarget(4, 4, { type: THREE.UnsignedByteType, format: THREE.RGBAFormat });
  const vs = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }';
  const wsp = { tD: { value: rt.depthTexture }, inv: { value: new THREE.Matrix4() }, pr: { value: new THREE.Matrix4() }, roz: { value: new THREE.Vector2() } };
  const mA = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false, uniforms: wsp, vertexShader: vs, fragmentShader: `
    varying vec2 v; uniform sampler2D tD; uniform mat4 inv, pr; uniform vec2 roz;
    vec3 P(vec2 u){ float d = texture2D(tD, u).x; vec4 q = inv * vec4(vec3(u, d) * 2. - 1., 1.); return q.xyz / q.w; }
    void main(){
      vec3 p = P(v); vec2 e = 1. / roz;
      if (p.z < -45.) { gl_FragColor = vec4(1.); return; }
      vec3 xa = P(v + vec2(e.x,0.)) - p, xb = p - P(v - vec2(e.x,0.)), ya = P(v + vec2(0.,e.y)) - p, yb = p - P(v - vec2(0.,e.y));
      vec3 n = normalize(cross(abs(xa.z) < abs(xb.z) ? xa : xb, abs(ya.z) < abs(yb.z) ? ya : yb));
      vec2 c = floor(mod(gl_FragCoord.xy, 4.)); float r0 = (c.x + c.y * 4.) / 16. * 6.2832;
      float R = .45, s = 0.; float px = min(R * pr[1][1] / -p.z * .5, .25);
      for (int i = 0; i < 14; i++) {
        float f = (float(i) + .5) / 14., t = r0 + float(i) * 2.39996;
        vec3 q = P(v + vec2(cos(t) * roz.y / roz.x, sin(t)) * px * f) - p;
        float l = length(q); s += max(dot(n, q) / (l + 1e-4) - .12, 0.) * smoothstep(R * 1.6, R * .3, l);
      }
      float o = clamp(1. - s / 14. * 2.1, 0., 1.); gl_FragColor = vec4(mix(o, 1., smoothstep(25., 45., -p.z)), clamp(-p.z / 60., 0., 1.), 0., 1.);
    }` });
  const mK = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { tC: { value: rt.texture }, tA: { value: ao.texture }, roz: wsp.roz, sila: { value: 1 } }, vertexShader: vs, fragmentShader: `
    varying vec2 v; uniform sampler2D tC, tA; uniform vec2 roz; uniform float sila;
    void main(){
      vec4 c = texture2D(tC, v); 
      if (sila > 0.) { vec2 s = texture2D(tA, v).xy; float a = 0., w = 0.;
        for (int i = -2; i < 2; i++) for (int j = -2; j < 2; j++) { vec2 q = texture2D(tA, v + (vec2(i, j) + .5) / roz).xy; float k = exp(-abs(q.y - s.y) * 900.) + 1e-3; a += q.x * k; w += k; }
        c.rgb *= mix(1., a / w, sila); }
      gl_FragColor = vec4(c.rgb, 1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mA), sc = new THREE.Scene();
  q.frustumCulled = false; sc.add(q);
  return {
    rozmiar(w, h) { rt.setSize(w, h); ao.setSize(w, h); wsp.roz.value.set(w, h); },
    rysuj(scene, camera, sila) {
      renderer.setRenderTarget(rt); renderer.render(scene, camera);
      if (sila > 0) { wsp.inv.value.copy(camera.projectionMatrixInverse); wsp.pr.value.copy(camera.projectionMatrix); q.material = mA; renderer.setRenderTarget(ao); renderer.render(sc, cam); }
      mK.uniforms.sila.value = sila; q.material = mK; renderer.setRenderTarget(null); renderer.render(sc, cam);
    },
  };
}
