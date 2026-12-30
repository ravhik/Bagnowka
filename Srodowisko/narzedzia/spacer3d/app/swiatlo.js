// Światło: niebo Rayleigha i Mie, słońce, pieczone odbicia (sondy z pieczenie.mjs), odbicia pokojowe, lampy z rozsyłem i zanikiem 1/r².
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { BARWA } from './lampy.js';

export const MAKS = 24;
const tab = (T, n = MAKS) => ({ value: Array.from({ length: n }, () => new T()) }), v3 = (x = 0, y = 0, z = 0) => ({ value: new THREE.Vector3(x, y, z) });
export const U = {
  uL: { value: new Float32Array(MAKS * 16) }, uN: { value: 0 },
  uG0: { value: null }, uG1: { value: null }, uGp: v3(), uGr: v3(1, 1, 1), uZen: v3(), uHor: v3(), uZie: v3(), uSr: v3(),
  uPok: { value: null }, uPc: v3(), uPb0: v3(), uPb1: v3(), uPm: { value: 0 }, uPO: { value: 0 }, uPP: { value: 0 }, uEk: { value: 1 }, uOkno: { value: 1 }, uSzN: { value: 1 }, uTan: { value: 0 }, uIn: { value: 0 }, uK0: tab(THREE.Vector3, 2), uK1: tab(THREE.Vector3, 2), uSl: v3(),
};
const PARS = `
varying vec3 vWP; varying float vFaz;
uniform vec4 uL[${MAKS * 4}]; uniform int uN;                       // lampa: położenie i moc, barwa, dwa narożniki pokoju
uniform mediump sampler3D uG0, uG1; uniform vec3 uGp, uGr, uZen, uHor, uZie, uSr, uPc, uPb0, uPb1, uK0[2], uK1[2]; uniform samplerCube uPok; uniform float uPm, uMak, uEk, uIn, uOkno, uSzN, uTan;
float hs(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float sz(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hs(i), hs(i+vec2(1,0)), f.x), mix(hs(i+vec2(0,1)), hs(i+vec2(1,1)), f.x), f.y); }
bool wPud(vec3 p, vec4 a, vec2 z){ return p.x>a.x && p.x<a.z && -p.z>a.y && -p.z<a.w && p.y>z.x && p.y<z.y; }
bool wDomu(vec3 p){
  vec2 d = vec2(-.12, 3.02), g = vec2(3.02, 7.3);
  if (wPud(p, vec4(.12,-9.95,7.9,-.13), d) || wPud(p, vec4(2.5,-13.32,17.8,-4.68), d) || wPud(p, vec4(13.7,-4.7,17.8,-3.5), d) || wPud(p, vec4(8.98,-17.45,17.8,-13.3), d)) return true;
  if (wPud(p, vec4(2.7,-13.2,17.5,-3.9), g) && p.y < 7.0 - .577*abs(-p.z+8.48)) return true;
  return wPud(p, vec4(9.0,-17.25,17.5,-8.48), g) && p.y < 6.7 - .577*abs(p.x-13.45);
}
vec3 rozp(float y){ return y > 0. ? mix(uSr, uZen, y * .35) : mix(mix(uSr, uZie, .5), uZie, -y); }
// natężenie z sond: barwa + kierunek dominujący (SH rzędu 1); poza siatką płynne przejście w niebo analityczne
vec3 giE(vec3 p, vec3 ng, vec3 n, float ost){
  vec3 u = (p + ng * .2 - uGp) / uGr; vec3 q = min(u, 1. - u) * uGr / .5; float w = smoothstep(0., 1., min(min(q.x, q.z), 1. - step(u.y, 0.) + min(q.y, 0.)));
  vec3 z = rozp(n.y) * PI; if (w < .001) return z;
  vec3 c = textureLod(uG0, u, 0.).rgb, k = textureLod(uG1, u, 0.).xyz; float l = dot(c, vec3(.3333)) + 1e-6;
  return mix(z, c * max(.04, 1. + ost * dot(k, n) / l), w);
}`;
const MAPY = `
#if defined( RE_IndirectDiffuse )
  vec3 wn = transformNormalByInverseViewMatrix( normal, viewMatrix ), wg = normalize( transformNormalByInverseViewMatrix( nonPerturbedNormal, viewMatrix ) );
  vec3 Egi = giE( vWP, wg, wn, 1. ) + uIn * ( .62 + .30 * wn.y + .16 * wn.x ); bool dom3 = wDomu( vWP + wg * .1 );
  /*LM*/
  irradiance += Egi;
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
  { float slGi = dot( Egi, vec3( .333 ) ), slN = max( dot( uSr, vec3( .333 ) ) * 3.1416, 1e-5 );
    bool wPok = uPm > .5 && uIn < .001 && all( greaterThan( vWP + wg * .05, uPb0 ) ) && all( lessThan( vWP + wg * .05, uPb1 ) );
    #define ODB( Nv, Ro, Wy ) { vec3 r_ = reflect( - geometryViewDir, Nv ); r_ = normalize( mix( r_, Nv, pow4( Ro ) ) ); r_ = transformDirectionByInverseViewMatrix( r_, viewMatrix ); \\
      if ( wPok ) { vec3 a_ = ( uPb1 - vWP ) / r_, b_ = ( uPb0 - vWP ) / r_, f_ = max( a_, b_ ); float t_ = min( min( f_.x, f_.y ), f_.z ); vec3 k_ = vWP + r_ * max( t_, 0. ) - uPc; Wy = textureLod( uPok, mix( k_, r_, Ro * Ro * .5 ), roughnessToMip( Ro ) ).rgb; } \\
      else if ( dom3 ) Wy = giE( vWP, wg, r_, 1.4 ) * RECIPROCAL_PI + uIn * ( .10 + .34 * smoothstep( -.1, .9, r_.y ) + .10 * smoothstep( .5, .9, r_.x ) ); \\
      else Wy = textureLod( envMap, r_, roughnessToMip( Ro ) ).rgb * mix( 1., clamp( slGi / slN * 1.4, .06, 1. ), .85 ); }
    ODB( geometryNormal, material.roughness, radiance )
    #ifdef USE_CLEARCOAT
      ODB( geometryClearcoatNormal, material.clearcoatRoughness, clearcoatRadiance )
    #endif
  }
  // z daleka wąskie fazy i szczeliny giną w cieniu, z bliska łapią refleks
  { float fz = 1. - vFaz * .72 * smoothstep( .7, 2.2, length( vViewPosition ) ); irradiance *= fz; radiance *= fz; }
#endif
#if defined( RE_Direct )
  for ( int i = 0; i < ${MAKS}; i ++ ) {
    if ( i >= uN || ! dom3 && vWP.y > 3.3 ) break;                                                    // prostopadłościan pokoju pod skosem wystaje ponad dach
    int il = i * 4; vec3 a = vWP + wg * .08 - uL[ il + 2 ].xyz, b = uL[ il + 3 ].xyz - vWP - wg * .08;
    if ( min( min( a.x, a.y ), a.z ) < 0. || min( min( b.x, b.y ), b.z ) < 0. ) continue;
    vec3 L = uL[ il ].xyz - vWP; float d2 = max( dot( L, L ), .5 ); L *= inversesqrt( d2 );
    if ( dot( wn, L ) <= 0. ) continue;
    float nl = dot( wn, L ), al = max( material.roughness * material.roughness, .02 ), a2 = al * al; vec3 V_ = normalize( cameraPosition - vWP ), H_ = normalize( L + V_ );
    float nh = max( dot( wn, H_ ), 0. ), nv = max( dot( wn, V_ ), .05 ), dn = nh * nh * ( a2 - 1. ) + 1., gv = .5 / mix( 2. * nl * nv, nl + nv, al );
    vec3 Fs = material.specularColorBlended + ( 1. - material.specularColorBlended ) * pow( 1. - max( dot( V_, H_ ), 0. ), 5. );
    vec3 Ei = uL[ il + 1 ].xyz * ( .12 + .88 * clamp( ( L.y + .1 ) / .75, 0., 1. ) ) * uL[ il ].w / d2 * nl;
    reflectedLight.directDiffuse += Ei * material.diffuseContribution * RECIPROCAL_PI * LMX;
    reflectedLight.directSpecular += Ei * Fs * min( gv * a2 / ( 3.1416 * dn * dn ), 40. );
  }
#endif`;
// gres na ścianach łazienek: płytki 120×60 z fugą 2 mm od poziomu posadzki
// mapa światła z Cycles: RGB niebo (radiancja kopuły 1), A lampy; słońce odbite z sond (kanał alfa uG0), szczegół z mapy normalnych wg kierunku światła sond
const LMP = { v: '\nattribute vec2 uv1; varying vec2 vLM;', p: '\nvarying vec2 vLM; uniform sampler2D uLm; uniform vec3 uLmM; uniform vec3 uSl; float wLM = 0.;', s: `
  wLM = uIn > .001 ? 0. : uLmM.z > 1.5 ? ( 1. - smoothstep( 11.6, 12.4, vWP.x ) * ( 1. - smoothstep( 11.4, 12., vWP.z ) ) ) * smoothstep( 8.1, 8.8, vWP.z ) : 1.;
`, e: `
  if ( wLM > 0. ) {
    vec4 lm_ = texture2D( uLm, vLM ); lm_ *= vec4( lm_.rgb, lm_.a * lm_.a ); vec3 nb = lm_.rgb * uLmM.x; nb = mix( nb, vec3( dot( nb, vec3( .3333 ) ) ), .35 );
    vec3 ug_ = ( vWP + wg * .2 - uGp ) / uGr; bool ws_ = all( greaterThan( ug_, vec3( 0. ) ) ) && all( lessThan( ug_, vec3( 1. ) ) );
    vec3 sr_ = uLmM.z > .5 ? mix( uSr, vec3( dot( uSr, vec3( .3333 ) ) ), .55 ) * vec3( 1.04, 1., .95 ) : uSr; vec3 El = PI * ( nb * sr_ + lm_.a * uLmM.y * vec3( 1., .76, .50 ) ) + ( ws_ ? textureLod( uG0, ug_, 0. ).a : 0. ) * uSl;
    if ( uTan < .5 ) { float r0 = dot( giE( vWP, wg, wg, 1. ), vec3( 1. ) ), r1 = dot( giE( vWP, wg, wn, 1. ), vec3( 1. ) ); El *= clamp( r1 / max( r0, 1e-5 ), .55, 1.6 ); }
    Egi = mix( Egi, El, wLM ); }
` };
const PLYTKI = `
  float plK = 0., plF = 0.;
  { vec3 p = vWP + normalize( cameraPosition - vWP ) * .06, n = abs( normalize( cross( dFdx( vWP ), dFdy( vWP ) ) ) );
    for ( int j = 0; j < 2; j ++ ) if ( n.y < .7 && all( greaterThan( p, uK0[ j ] ) ) && all( lessThan( vec3( p.x, vWP.y, p.z ), uK1[ j ] ) ) ) { plK = 1.; vec2 t = vec2( n.x > n.z ? vWP.z : vWP.x, vWP.y ) - vec2( n.x > n.z ? uK0[ j ].z : uK0[ j ].x, 0. ), c = t / vec2( 1.2, .6 ), f = fract( c ); vec2 e2 = min( f, 1. - f ) * vec2( 1.2, .6 ); float px = length( fwidth( t ) ) * .7;
      plF = ( 1. - smoothstep( .001, .001 + max( px, .0006 ), min( e2.x, e2.y ) ) ) * min( 1., .0022 / max( px, .0008 ) + .25 ); float ch = sz( t * 2.3 + hs( floor( c ) ) * 40. ), zy = exp( - abs( sz( t * 1.4 + ch * .8 + hs( floor( c ) ) * 17. ) - .5 ) * 60. );
      diffuseColor.rgb = mix( vec3( .716, .658, .578 ) * ( .95 + ch * .07 + hs( floor( c ) + 5. ) * .03 - zy * .07 ), vec3( .47, .42, .36 ), plF ); } }`;
const NORM = `
#ifdef USE_NORMALMAP_TANGENTSPACE
  { vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2. - 1.; mapN.z = sqrt( saturate( 1. - dot( mapN.xy, mapN.xy ) ) ); mapN.xy *= normalScale; normal = normalize( tbn * mapN ); }
#endif`;
// rury: 0 tworzywo, 1 ocynk spiralny, 2 miedź, 3 rura karbowana, 4 kanał prostokątny ocynkowany
const RURA = {
  pars: '\nvarying vec2 vRU; uniform float uTyp, uPO, uPP; uniform vec3 uKB; uniform vec2 uObr; float pasR = 0., hR = 0.;',
  mat: `
  { float od = length( vViewPosition ), bl = 1. - smoothstep( 2., 7., od ), l = vRU.x, kr = uTyp > 3.5 ? 0. : abs( fract( vRU.y + .02 ) - .25 );
    float s = sz( vec2( l * 60., vRU.y * uObr.y * 60. ) );
    if ( uTyp > .5 && ( uTyp < 1.5 || uTyp > 3.5 ) ) { vec2 g = vec2( l, vRU.y * uObr.y ) * 34.; g += vec2( sz( g * 1.7 ), sz( g * 1.7 + 9. ) ) * 1.2; float k = hs( floor( g ) ); diffuseColor.rgb *= .84 + k * .2; roughnessFactor += ( k - .5 ) * .2; }
    if ( uTyp > .5 && uTyp < 1.5 ) { float f = fract( l / .11 + vRU.y ); hR = ( smoothstep( .0, .05, f ) - smoothstep( .07, .12, f ) ) * .0016 * bl; diffuseColor.rgb *= 1. - .25 * bl * smoothstep( .1, .0, abs( f - .13 ) ); }
    if ( uTyp > 1.5 && uTyp < 2.5 ) { float p = sz( vec2( l * 9., vRU.y * 3. ) ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .30, .13, .075 ), smoothstep( .45, .95, p ) * .55 ); roughnessFactor += p * .22; }
    if ( uTyp > 2.5 && uTyp < 3.5 ) { float w = .5 + .5 * sin( l * 6.2832 / .011 ); hR = w * .0022 * bl; diffuseColor.rgb *= 1. - ( 1. - w ) * .45 * bl; }
    if ( uTyp < .5 ) { roughnessFactor += ( s - .5 ) * .12; diffuseColor.rgb *= .97 + s * .05; }
    float dal = smoothstep( 4., 12., od ), op = step( fract( l / .8 + .06 ), uObr.x / .8 );
    pasR = max( max( op, step( kr, .045 ) * step( uTyp, .5 ) ), max( dal, uPP ) ) * uPO;
    diffuseColor.rgb = mix( diffuseColor.rgb, uKB, pasR ); metalnessFactor *= 1. - pasR; roughnessFactor = clamp( mix( roughnessFactor, .45, pasR ), .06, 1. ); }`,
  norm: `
  if ( uTyp > .5 ) { vec3 q0 = dFdx( - vViewPosition ), q1 = dFdy( - vViewPosition ); float h0 = dFdx( hR ), h1 = dFdy( hR ); vec3 r1 = cross( q1, normal ), r2 = cross( normal, q0 ); float dt = dot( q0, r1 ) * faceDirection; normal = normalize( abs( dt ) * normal - sign( dt ) * ( h0 * r1 + h1 * r2 ) * .6 ); }`,
};
const bezRect = THREE.ShaderChunk.lights_fragment_begin.replace('RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );',
  'if ( all( greaterThan( vWP, uPb0 ) ) && all( lessThan( vWP, uPb1 ) ) ) { vec3 dd = reflectedLight.directDiffuse; RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight ); reflectedLight.directDiffuse = mix( dd, reflectedLight.directDiffuse, .3 ); }');
if (bezRect === THREE.ShaderChunk.lights_fragment_begin) throw new Error('zmieniony shader świateł three.js');

export function podepnij(m, { mak = 0, rura = null, lisc = false, plytki = false, gltf = false, lm = null, przeswit = false, szyba = false, rama = false } = {}) {
  // stałe mieszanie (alfa = 1 dla nieprzezroczystych): przejście w X-Ray nie wymaga nowej kompilacji shaderów
  m.forceSinglePass = true; m.blending = THREE.CustomBlending; m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor;
  const wl = { uMak: { value: mak } };
  if (lm) Object.assign(wl, { uLm: { value: lm.t }, uLmM: { value: lm.m } });
  if (rura) Object.assign(wl, { uTyp: { value: rura.typ }, uKB: { value: new THREE.Color(rura.kol) }, uObr: { value: new THREE.Vector2(rura.op ?? .04, rura.ob ?? .1) } });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, wl);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; attribute vec4 faz; varying float vFaz;' + (rura ? '\nvarying vec2 vRU;' : '') + (lm ? LMP.v : ''))
      .replace('#include <project_vertex>', `#include <project_vertex>
      ${rura ? 'vRU = uv;' : ''} ${lm ? 'vLM = uv1;' : ''} vFaz = faz.x;
      { vec4 q = vec4(transformed, 1.);
      #ifdef USE_INSTANCING
        q = instanceMatrix * q;
      #endif
      vWP = (modelMatrix * q).xyz; }`);
    let f = s.fragmentShader; const z = (a, b) => { if (!f.includes(a)) throw new Error('brak fragmentu shadera ' + a); f = f.replace(a, () => b); };
    z('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + PARS + (rura ? RURA.pars : '') + (lm ? LMP.p + '\n#define LMX ( 1. - wLM * step( .5, uLmM.z ) )' : '\n#define LMX 1.'));
    z('#include <color_fragment>', '#include <color_fragment>\n' + (plytki ? PLYTKI : '') + '\n if (uMak > 0.) { vec2 q = abs(vViewPosition.z) < 400. ? vWP.xz + vWP.y * .7 : vec2(0.); diffuseColor.rgb *= 1. + uMak * ((sz(q * .55) + sz(q * 1.9 + 7.) * .6 + sz(q * .13 + 3.) * .8) / 1.2 - 1.); }');
    if (!gltf) z('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness;\n#ifdef USE_NORMALMAP\n roughnessFactor *= texture2D(normalMap, vNormalMapUv).b;\n#endif' + (plytki ? '\nroughnessFactor = mix(roughnessFactor, mix(.2 + .1 * sz(vWP.xz * 5. + vWP.y * 4.), .85, plF), plK);' : ''));
    z('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>' + (rura ? RURA.mat : ''));
    if (lisc) z('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0'));     // liść świeci z obu stron tak samo
    if (!gltf) z('#include <normal_fragment_maps>', (plytki ? NORM.replace('*= normalScale', '*= normalScale * (1. - plK)') : NORM) + (rura ? RURA.norm : ''));
    z('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= ' + (rura ? 'pasR / uEk;' : '1.;'));
    let sw = bezRect; const kier = '#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )'; if (!sw.includes(kier)) throw new Error('zmieniony shader świateł three.js');
    if (lm) sw = LMP.s + sw.replace(kier, 'reflectedLight.directDiffuse *= LMX;\n' + kier).replace('reflectedLight.directDiffuse, .3 )', 'reflectedLight.directDiffuse, .3 * ( 1. - wLM ) )');
    if (przeswit) { const i = sw.indexOf(kier), re = 'RE_Direct( directLight,', j = sw.indexOf(re, i); sw = sw.slice(0, j) + 'reflectedLight.directDiffuse += directLight.color * vec3( .42, .5, .2 ) * saturate( - dot( geometryNormal, directLight.direction ) ) * material.diffuseContribution * RECIPROCAL_PI; ' + sw.slice(j); }
    z('#include <lights_fragment_begin>', sw);
    z('#include <lights_fragment_maps>', MAPY.replace('/*LM*/', () => lm ? LMP.e : ''));
    z('#include <fog_fragment>', '#include <fog_fragment>\n if ( uOkno < .999 && uIn < .001 && ! wDomu( vWP' + (rama ? ' + normalize( cameraPosition - vWP ) * .45' : '') + ' ) ) gl_FragColor.rgb *= uOkno;');       // widok za oknem ma własną ekspozycję, jak zdjęcie wnętrza złożone z dwóch naświetleń
    if (szyba) z('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n diffuseColor.rgb *= .12;');       // czysta szyba odbija, nie świeci światłem rozproszonym
    if (szyba) z('  // z daleka wąskie fazy', '  radiance *= uSzN;\n  // z daleka wąskie fazy');
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => 'dom3d' + (rura ? 'r' : '') + (lisc ? 'l' : '') + (plytki ? 'p' : '') + (gltf ? 'g' : '') + (lm ? 'm' : '') + (przeswit ? 's' : '') + (szyba ? 'o' : '') + (rama ? 'f' : '');
  return m;
}

const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), gl = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export function slonce(h) {                            // 21 czerwca, Białystok 53,13° N; południe słoneczne ok. 12:30
  const lat = .9273, dec = .409, H = (h - 12.5) * Math.PI / 12;
  const al = Math.asin(Math.sin(lat) * Math.sin(dec) + Math.cos(lat) * Math.cos(dec) * Math.cos(H));
  const az = Math.atan2(-Math.cos(dec) * Math.sin(H), Math.sin(dec) * Math.cos(lat) - Math.cos(dec) * Math.sin(lat) * Math.cos(H));
  return { al, az, dir: new THREE.Vector3(Math.cos(al) * Math.sin(az), Math.sin(al), -Math.cos(al) * Math.cos(az)) };
}

// Pieczone sondy: suma ważona zestawów (niebo × barwa nieba, słońce między dwiema godzinami, lampy) wpisana do dwóch tekstur 3D
// pokoje: funkcja (x, y, z) → numer pomieszczenia sondy albo −1 (na zewnątrz); poziomy lamp i nieba osobno dla każdego pokoju
export function globalne(gi, bin, pokoje, bezOkien) {
  const [X, Y, Z] = gi.n, N = X * Y * Z, NS = gi.godz.length + 3, a = [0, 1].map(() => new Float32Array(N * 4)), pol = [0, 1].map(() => new Uint16Array(N * 4)), hf = THREE.DataUtils.toHalfFloat;
  const T = pol.map(d => { const t = new THREE.Data3DTexture(d, X, Y, Z); t.type = THREE.HalfFloatType; t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; return t; });
  U.uG0.value = T[0]; U.uG1.value = T[1]; U.uGr.value.set(X, Y, Z).multiplyScalar(gi.s); U.uGp.value.fromArray(gi.p).addScalar(-gi.s / 2);
  const PK = new Int8Array(N); for (let i = 0, z = 0; z < Z; z++) for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++, i++) PK[i] = pokoje(gi.p[0] + x * gi.s, gi.p[1] + y * gi.s, gi.p[2] + z * gi.s);
  const kw = Float32Array.from({ length: 256 }, (_, i) => (i / 255) ** 4);
  return {
    ustaw(h, niebo, sl, lampy, F, Nb) {                    // lampy: poziom na zewnątrz, F i Nb: poziom lamp i część nieba w pokojach
      const sr = c => { let s = 0, n = 0; bezOkien.forEach((b, i) => { if (b === c) { s += F[i]; n++; } }); return n ? s / n : 0; }, Sr = [sr(false), sr(true)];
      a[0].fill(0); a[1].fill(0);
      const G = gi.godz, w = Array.from({ length: NS }, () => null); w[0] = niebo;
      if (sl && h > G[0] - 1 && h < G.at(-1) + 1) { let i = 0; while (i < G.length - 2 && h > G[i + 1]) i++; const t = Math.min(1, Math.max(0, (h - G[i]) / (G[i + 1] - G[i]))); w[i + 1] = sl.map(v => v * (1 - t)); w[i + 2] = sl.map(v => v * t); }
      if (sl) { const e = (sl[0] + sl[1] + sl[2]) / 3 || 1; U.uSl.value.fromArray(sl).multiplyScalar(.6 / e).addScalar(.4); }
      if (lampy > .01 || Sr[0] > .001) w[NS - 2] = [1, 1, 1]; if (Sr[1] > .001) w[NS - 1] = [1, 1, 1];
      w.forEach((k, s) => {
        if (!k || k[0] + k[1] + k[2] < 1e-5) return;
        const o = s * 6 * N, [kr, kg, kb] = k.map(v => v * gi.maks[s]), A = a[0], B = a[1], f = 2 / 63;
        for (let i = 0; i < N; i++) { const pk = PK[i], m = s < NS - 2 ? pk < 0 ? 1 : Nb[pk] : pk < 0 ? s === NS - 2 ? lampy : Sr[1] : bezOkien[pk] === (s === NS - 1) ? F[pk] : Sr[s - NS + 2] * F[pk]; if (m < .002) continue; let r = kw[bin[o + i]] * kr, g = kw[bin[o + N + i]] * kg, b = kw[bin[o + 2 * N + i]] * kb; r *= m; g *= m; b *= m; const e = (r + g + b) / 3, l = e * f, q = i * 4; if (s < NS - 2) { r += (e - r) * .4; g += (e - g) * .4; b += (e - b) * .4; } A[q] += r; A[q + 1] += g; A[q + 2] += b; if (s && s < NS - 2) A[q + 3] += e; B[q] += (bin[o + 3 * N + i] - 64) * l; B[q + 1] += (bin[o + 4 * N + i] - 64) * l; B[q + 2] += (bin[o + 5 * N + i] - 64) * l; }
      });
      for (let j = 0; j < 2; j++) { for (let i = 0; i < N * 4; i++) pol[j][i] = hf(a[j][i]); T[j].needsUpdate = true; }
    },
    jasnosc(p) { const i = [p.x, p.y, p.z].map((v, k) => Math.min(gi.n[k] - 1, Math.max(0, Math.round((v - gi.p[k]) / gi.s)))), q = (i[0] + X * (i[1] + Y * i[2])) * 4; return (a[0][q] + a[0][q + 1] + a[0][q + 2]) / 3; },
  };
}
export const wDomu = p => { const y = -p.z, w = (a, b, c, d, z0, z1) => p.x > a && y > b && p.x < c && y < d && p.y > z0 && p.y < z1; return w(.12, -9.95, 7.9, -.13, -.2, 3.02) || w(2.5, -13.32, 17.8, -4.68, -.2, 3.02) || w(13.7, -4.7, 17.8, -3.5, -.2, 3.02) || w(8.98, -17.45, 17.8, -13.3, -.2, 3.02) || w(2.7, -17.25, 17.5, -3.9, 3.02, 7.2); };

const ZM = [new THREE.Vector3(.014, .040, .092), new THREE.Vector3(.062, .070, .088)];
export function niebo(scene, renderer) {
  const sky = new Sky(), m = sky.material, dod = { uK: { value: .17 }, uNoc: { value: 0 }, uNz: { value: new THREE.Vector3() }, uNh: { value: new THREE.Vector3() }, uDol: { value: new THREE.Vector3() }, uWid: { value: 1 }, uZm: { value: 0 }, uSd: { value: new THREE.Vector3() }, uOkno: U.uOkno };
  Object.assign(m.uniforms, dod); m.fog = false; m.toneMapped = false;
  const kon = 'gl_FragColor = vec4( texColor, 1.0 );'; if (!m.fragmentShader.includes(kon)) throw new Error('zmieniony shader nieba three.js');
  m.fragmentShader = m.fragmentShader.replace('void main() {', `uniform float uK, uNoc, uWid, uZm, uOkno; uniform vec3 uNz, uNh, uDol, uSd;
    float hsN(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7))) * 43758.5453); }
    void main() {`).replace(kon, `vec3 nd = normalize( vWorldPosition - cameraPosition ); vec3 wy = min( texColor * uK, vec3( 14. ) ); float yy = nd.y;
      wy += mix( uNh, uNz, pow( max( yy, 0. ), .5 ) );
      if ( uWid > .5 ) {
        wy = mix( wy, vec3( dot( wy, vec3( .3, .55, .15 ) ) ) * vec3( .95, 1., 1.07 ), .26 * ( 1. - uNoc ) ) * mix( 1.25, 1., uNoc );                       // tylko widok: światło sceny liczone jest z nieba bez tej korekty
        float ku = max( dot( normalize( nd.xz + 1e-5 ), uSd.xz ), 0. ); wy += ( vec3( .085, .040, .018 ) * exp( - max( yy, 0. ) * 9. ) + vec3( .010, .012, .020 ) * exp( - max( yy, 0. ) * 3.5 ) ) * uZm * ( .12 + .88 * ku * ku * ku );   // zorza po zachodzie
        if ( uNoc > .01 && yy > 0. ) { vec3 p = nd * 260., g = floor( p ); float h = hsN( g ), j = hsN( g + 3. ); vec3 o = vec3( hsN( g + 5. ), hsN( g + 7. ), hsN( g + 9. ) ) * .5 + .25;
          wy += step( .991, h ) * smoothstep( .16 + .10 * j, .02, length( p - g - o ) ) * ( .05 + j * j * j * j * .8 ) * mix( vec3( 1., .86, .7 ), vec3( .8, .9, 1. ), hsN( g + 11. ) ) * uNoc * uNoc * smoothstep( .02, .35, yy ); } }
      wy = mix( wy, uDol, smoothstep( .004, -.03, yy ) );
      gl_FragColor = vec4( wy * ( uWid > .5 ? uOkno : 1. ), 1.0 );`);
  sky.scale.setScalar(280); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);
  Object.assign(m.uniforms.cloudScale, { value: .00024 }); m.uniforms.cloudCoverage.value = .36; m.uniforms.cloudDensity.value = .35; m.uniforms.mieCoefficient.value = .004; m.uniforms.mieDirectionalG.value = .8; m.uniforms.rayleigh.value = 1.3;
  const sun = new THREE.DirectionalLight('#fff', 3);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.0;
  Object.assign(sun.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, near: 1, far: 140 });
  sun.shadow.bias = -.00025; sun.shadow.normalBias = .028; sun.target.position.set(8.5, 0, 12.5); sun.shadow.autoUpdate = false;
  scene.add(sun, sun.target);
  let kierSl = new THREE.Vector3(0, 1, 0), wWnetrzu = false;
  const sN = new THREE.Scene(), mala = new THREE.WebGLCubeRenderTarget(16, { type: THREE.HalfFloatType, generateMipmaps: false }), kam = new THREE.CubeCamera(.1, 600, mala), buf = new Uint16Array(16 * 16 * 4), pm = new THREE.PMREMGenerator(renderer), fh = THREE.DataUtils.fromHalfFloat;
  let env = null, bok = 256;
  const wNiebie = f => { sN.add(sky); m.uniforms.showSunDisc.value = 0; dod.uWid.value = 0; try { return f(); } finally { m.uniforms.showSunDisc.value = 1; dod.uWid.value = 1; scene.add(sky); } };
  return {
    sun, sky, pm,
    // barwa nieba odczytana z samego nieba: średnia półkuli, zenit i horyzont
    ustaw(h) {
      const s = slonce(h), a = s.al * 57.3, dz = gl(-7, 12, a), noc = 1 - gl(-9, 0, a), zl = gl(-5, 3, a) * (1 - gl(9, 26, a)), u = m.uniforms;
      u.sunPosition.value.copy(s.dir); u.uNoc.value = noc; u.uNz.value.set(.004, .0075, .02).multiplyScalar(noc * 1.6); u.uNh.value.set(.012, .017, .034).multiplyScalar(noc * 1.6);
      { const zm = gl(-10, -2.5, a) * (1 - gl(-1, 6, a)); u.uNz.value.addScaledVector(ZM[0], zm); u.uNh.value.addScaledVector(ZM[1], zm); }       // zmierzch cywilny: model nieba gaśnie razem ze słońcem, prawdziwe niebo świeci jeszcze ok. pół godziny
      const kol = mix([1, .955, .87], [1, .56, .27], Math.min(1, zl * 1.15)), ks = a < -1.5, moc = ks ? .15 * gl(-1.5, -7, a) : 6.2 * gl(-1.5, 11, a), kier = ks ? new THREE.Vector3(-.45, .78, .43).normalize() : s.dir;
      kierSl.copy(kier);
      sun.color.setRGB(...(ks ? [.6, .72, 1] : kol)); sun.intensity = moc; sun.position.copy(sun.target.position).addScaledVector(kier, 65); sun.shadow.needsUpdate = true;
      u.uDol.value.set(0, 0, 0); u.uZm.value = gl(-15, -5, a) * (1 - gl(-1, 4, a)); u.uSd.value.set(s.dir.x, 0, s.dir.z).normalize();
      const S = [0, 0, 0], Zn = [0, 0, 0], Ho = [0, 0, 0]; let n = 0, nz = 0, nh = 0;
      wNiebie(() => kam.update(renderer, sN));
      for (const f of [0, 1, 2, 4, 5]) { renderer.readRenderTargetPixels(mala, 0, 0, 16, 16, buf, f); for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) { const p = (y * 16 + x) * 4, c = [fh(buf[p]), fh(buf[p + 1]), fh(buf[p + 2])]; if (f === 2) { for (let k = 0; k < 3; k++) { S[k] += c[k]; if (x > 5 && x < 10 && y > 5 && y < 10) Zn[k] += c[k]; } n++; if (x > 5 && x < 10 && y > 5 && y < 10) nz++; } else { const g = y === 7 || y === 8; if (g) { for (let k = 0; k < 3; k++) Ho[k] += c[k] * 2; nh++; } else if (c[0] + c[1] + c[2] > 1e-6) { for (let k = 0; k < 3; k++) S[k] += c[k] * .8; n += .8; } } } }
      // balans bieli aparatu: światło nieba w pomieszczeniach mniej nasycone niż samo niebo
      const sz = q => { const l = q[0] * .3 + q[1] * .55 + q[2] * .15; return q.map(v => v * .42 + l * .58); }, sr = sz(S.map(v => v / n)), zen = Zn.map(v => v / nz), hor = Ho.map(v => v / nh), wzm = 1 + noc * .8;
      const E = sr.map((v, k) => v * Math.PI + moc * Math.max(0, kier.y) * (ks ? [.6, .72, 1] : kol)[k]), zie = E.map((v, k) => v * [.11, .13, .06][k] / Math.PI);
      U.uSr.value.fromArray(sr).multiplyScalar(wzm); U.uZen.value.fromArray(zen).multiplyScalar(wzm); U.uHor.value.fromArray(hor); U.uZie.value.fromArray(zie); u.uDol.value.fromArray(zie);
      if (scene.fog) scene.fog.color.setRGB(...hor.map((v, k) => Math.min(1.2, v * .5 + sr[k] * .5)));
      this.moc = moc; this.dane = { sr, zen, hor, E };
      return { noc, dz, a, zl, niebo: sr.map(v => v * wzm), slonce: ks ? null : kol.map(v => (v + ((kol[0] + kol[1] + kol[2]) / 3 - v) * .5 * zl) * moc), Ezew: (E[0] + E[1] + E[2]) / 3 };
    },
    otoczenie(px = bok) { bok = px; const n = wNiebie(() => pm.fromScene(sN, 0, .1, 600, { size: px })); scene.environment = n.texture; env?.dispose(); env = n; },
    zakresCienia(wn) {
      if (wn === wWnetrzu) return;
      wWnetrzu = wn;
      const r = wn ? 13 : 24;
      Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 1, far: 140 });
      sun.shadow.camera.updateProjectionMatrix();
      if (wn) sun.target.position.set(9.0, 1.4, 9.2); else sun.target.position.set(8.5, 0, 12.5);
      sun.target.updateMatrixWorld();
      sun.position.copy(sun.target.position).addScaledVector(kierSl, 65);
      sun.shadow.needsUpdate = true;
    },
  };
}
export { BARWA };
