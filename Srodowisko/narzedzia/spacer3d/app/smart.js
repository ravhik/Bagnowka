// Smart Home w spacerze: poziomy obwodów światła, klawisze ścienne, sceny, osłony i czujniki obecności. Dane: smart_home.yaml (przez lm_koduj.py → smart.json).
import * as THREE from 'three';
import { BEZ_OKIEN } from './lampy.js';
import { podepnij } from './swiatlo.js';

const cl = (v, a, b) => Math.min(b, Math.max(a, v)), swi = p => p <= 0 ? 0 : (p / 100) ** 1.8;        // poziom w % → strumień: ściemnianie odbierane przez oko jako równe
export const DWA = 330, DLUGO = 550;                                                              // ms: okno dwukliku i próg przytrzymania

export function smart(SM, X) {
  const { D, stan, scene, cam, drzwi, partie } = X, OB = SM.obwody, N = Object.keys(OB), ust = new Map(), obec = new Map(), akt = Object.fromEntries(N.map(k => [k, 0])), osl = {}, kierDim = {};
  let ciemno = 0, zmiana = true, czekaSondy = 0, folia = false, stare = '';
  const Ob = {
    akt, osl, obecnosc: false, F: {}, G: {}, stacje: [],
    noc: () => stan.czas >= 22 || stan.czas < 6,
    baza(k) { const o = OB[k]; if (stan.lampy === 'wyl') return 0; if (o.noc) return 0; if (stan.lampy === 'wl') return 100; const c = Ob.obecnosc && CZU.some(q => q.ob.has(k)); return c ? 0 : jest === o.pok && W_DZIEN.has(k) ? 100 : Math.round((BEZ_OKIEN.has(o.pok) ? 1 : ciemno) * 100); },
    poziom: k => ust.get(k) ?? obec.get(k) ?? Ob.baza(k),
    ustaw(k, p) { ust.set(k, cl(Math.round(p), 0, 100)); zmiana = true; },
    ustawCiemno(c) { ciemno = c; zmiana = true; },
    reset(wsz = true) { ust.clear(); obec.clear(); if (wsz) for (const o of Object.values(osl)) { o.cel = 0; o.lamC = 0; } zmiana = true; },
    // średni poziom światła w pokoju: sufit waży najwięcej, taśmy i oprawy nocne mniej
    pokoj(id) { let s = 0, w = 0; for (const k of N) { const o = OB[k]; if (o.pok !== id) continue; const g = o.noc && !o.p.some(p => /^[A-ZŁŚ]\S*a$/.test(p)) ? .06 : /LED|Halo|Witryna|Wnęka|lustr/i.test(o.n) ? .3 : 1; if (!o.noc) w += g; s += swi(Ob.poziom(k)) * g; } return w ? Math.min(1, s / w) : swi(ciemno * 100); },
    niebo(id) { return Ob.G[id] ?? 1; },
  };
  // pokoje z małym oknem: w projekcie czujnik zapala w nich światło główne także w dzień; w trybie automatycznym wystarczy wejść
  let jest = null; const W_DZIEN = new Set(['1.01', '1.03', '1.05'].flatMap(p => Object.values(SM.czujniki).filter(c => c.pok === p).flatMap(c => Object.keys(c.dzien ?? {}))));
  const CZU = Object.entries(SM.czujniki).map(([id, c]) => ({ id, ...c, ob: new Set([...Object.keys(c.dzien ?? {}), ...Object.keys(c.noc ?? {})]), t: null }));

  // ------------------------------------------------ działania klawiszy
  const proc = k => OB[k].sc ? `${Ob.poziom(k)}%` : Ob.poziom(k) > 0 ? 'włączone' : 'zgaszone';
  function ustawWiele(U) { for (const [k, p] of Object.entries(U)) Ob.ustaw(k, p); }
  function scena(n) {
    const s = SM.sceny[n]; if (!s) throw new Error('brak sceny ' + n);
    if (s.wszystko != null) for (const k of N) Ob.ustaw(k, s.wszystko);
    if (s.ust) ustawWiele(s.ust); if (s.osl) ruchOsl(s.osl, s.kier);
    X.komunikat('Scena ' + n); return n;
  }
  function wykonaj(a) {
    if (a.scena) { scena(a.scena); return X.komunikat(a.n); }
    let op = a.txt ?? '';
    if (a.tog) { const on = a.tog.some(k => Ob.poziom(k) > 0); for (const k of a.tog) Ob.ustaw(k, on ? 0 : a.na?.[k] ?? 100); op = on ? 'zgaszone' : a.tog.length === 1 ? proc(a.tog[0]) : 'włączone'; }
    if (a.ust) ustawWiele(a.ust);
    if (a.osl) op = ruchOsl(a.osl, a.kier);
    if (a.lamele) { for (const n of a.lamele) { osl[n].lamC = osl[n].lamC > .5 ? 0 : 1; if (osl[n].cel < .5) osl[n].cel = 1; } op = osl[a.lamele[0]].lamC ? 'zamknięte' : 'uchylone'; }
    if (a.folia) { folia = !folia; Ob.szyba.visible = folia; zmiana = true; op = folia ? 'mleczna' : 'przezroczysta'; }
    if (a.brama) { const b = drzwi.find(d => d.t === 'brama'); b.wym = b.wym != null ? 1 - b.wym : b.cel ? 0 : 1; op = b.wym ? 'otwiera się' : 'zamyka się'; }
    X.komunikat(a.n, op);
  }
  function ruchOsl(L, kier) {
    const O = L.map(n => osl[n]).filter(Boolean), rusza = O.some(o => Math.abs(o.a - o.cel) > .01);
    if (rusza) { for (const o of O) o.cel = o.a; return 'zatrzymane'; }                          // w ruchu każdy klawisz zatrzymuje
    const c = kier === 0 ? (O.some(o => o.cel < .5) ? 1 : 0) : kier < 0 ? 1 : 0; for (const o of O) { o.cel = c; o.lamC = 0; } return c ? 'zamykają się' : 'otwierają się';
  }

  // ------------------------------------------------ stacje klawiszy: położenie z brył osprzętu
  function stacje() {
    const B = new Map(), v = new THREE.Vector3();
    for (const m of partie) {
      const L = m.userData.el; if (!L) continue;
      L.forEach(([id, od], j) => {
        const n = D.elementy[id][0].split(' ')[0]; if (D.elementy[id][2] !== 'osprzet' || !(n in SM.klawisze) && n !== 'HA1') return;
        const g = m.geometry, ix = g.index, pz = g.attributes.position, b = B.get(n) ?? new THREE.Box3(); m.updateWorldMatrix(true, false);
        for (let i = od * 3; i < (L[j + 1]?.[1] * 3 || (ix ? ix.count : pz.count)); i++) b.expandByPoint(v.fromBufferAttribute(pz, ix ? ix.getX(i) : i).applyMatrix4(m.matrixWorld)); B.set(n, b);
      });
    }
    for (const [id, b] of B) {
      const p = D.punkty.find(q => q.id === id), pk = D.pokoje.find(q => q.id === p.p), s = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3()), xx = s.x < s.z;
      const w = (x, y) => X.wPoly(pk.obrys, x, y), f = z => w(xx ? c.x + z * .15 : c.x, xx ? -c.z : -c.z - z * .15), a = f(1), q = f(-1);
      const zn = a !== q ? (a ? 1 : -1) : Math.sign(xx ? (pk.b[0] + pk.b[2]) / 2 - c.x : -(pk.b[1] + pk.b[3]) / 2 - c.z), n = new THREE.Vector3(xx ? zn : 0, 0, xx ? 0 : zn), pr = new THREE.Vector3(0, 1, 0).cross(n);
      const kl = SM.klawisze[id], il = kl ? Object.keys(kl).length : 1, kol = il === 1 ? 1 : 2, rz = Math.ceil(il / kol), ha = id === 'HA1', sz = ha ? xx ? s.z : s.x : .055, wy = ha ? s.y : .055;
      c.addScaledVector(n, (xx ? s.x : s.z) / 2); Ob.stacje.push({ id, pok: p.p, k: +(p.p[0] === '2'), c, n, pr, kl, kol, rz, sz, wy, ha, ram: ha ? 0 : .02, pola: SM.pola[id] });      // pola: ramka z kilkoma mechanizmami (P-331)
      if (SM.pola[id]) { const s0 = Ob.stacje.at(-1); s0.sz = (xx ? s.z : s.x) - .04; s0.wy = s.y - .04; }
    }
    const br = Object.keys(SM.klawisze).filter(k => !B.has(k)); if (br.length) console.warn('stacje bez bryły:', br.join());
  }
  // klawisz pod promieniem: { s, nr }
  const pl = new THREE.Vector3(), OTW = new Set(['1.09', '1.10', '1.11']);
  function podPromieniem(ray, pok) {
    let naj = null, tm = 4;
    for (const s of Ob.stacje) {
      if (pok !== s.pok && !(OTW.has(pok) && OTW.has(s.pok)) && s.c.distanceTo(cam.position) > 1.3) continue;
      const d = ray.direction.dot(s.n); if (d > -.05) continue;
      const t = pl.copy(s.c).sub(ray.origin).dot(s.n) / d; if (t < 0 || t > tm) continue;
      pl.copy(ray.direction).multiplyScalar(t).add(ray.origin).sub(s.c); const u = pl.dot(s.pr) / s.sz + .5, v = .5 - pl.y / s.wy, z = s.ram / s.sz;
      if (u < -z || u > 1 + z || v < -z || v > 1 + z) continue;
      if (s.pola) {
        const x = pl.dot(s.pr), e = Object.entries(s.pola).find(([, q]) => Math.abs(x - q[0]) <= q[2] / 2 && Math.abs(pl.y - q[1]) <= q[3] / 2);
        tm = t; naj = e ? { s, nr: +e[0] } : null; continue;
      }
      tm = t; naj = { s, nr: s.ha ? 1 : cl(Math.floor(v * s.rz), 0, s.rz - 1) * s.kol + cl(Math.floor(u * s.kol), 0, s.kol - 1) + 1 };
    }
    return naj;
  }
  const ramka = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: '#ffb040', transparent: true, opacity: .42, depthWrite: false, toneMapped: false })); ramka.visible = false; ramka.renderOrder = 20; scene.add(ramka);
  Ob.zaznacz = q => {
    const kl = q ? q.s.id + q.nr : ''; if (kl === stare) return false; stare = kl; ramka.visible = !!q; if (!q) return true;
    if (q.s.pola) { const { s, nr } = q, p = s.pola[nr]; ramka.position.copy(s.c).addScaledVector(s.pr, p[0]).addScaledVector(s.n, .0025); ramka.position.y += p[1]; ramka.scale.set(p[2] - .002, p[3] - .002, 1); ramka.lookAt(ramka.position.x + s.n.x, ramka.position.y, ramka.position.z + s.n.z); return true; }
    const { s, nr } = q, i = (nr - 1) % s.kol, j = Math.floor((nr - 1) / s.kol); ramka.position.copy(s.c).addScaledVector(s.pr, ((i + .5) / s.kol - .5) * s.sz).addScaledVector(s.n, .0025); ramka.position.y += (.5 - (j + .5) / s.rz) * s.wy;
    ramka.scale.set(s.sz / s.kol - .002, s.wy / s.rz - .002, 1); ramka.lookAt(ramka.position.x + s.n.x, ramka.position.y, ramka.position.z + s.n.z); return true;
  };
  Ob.opis = q => { if (q.s.ha) return ['Panel HA1', 'Otwórz sterowanie domem']; const a = q.s.kl[q.nr]; return [a.k.n, [a.dd && `dwuklik: ${a.dd.n}`, a.d ? `przytrzymaj: ${a.d.n}` : a.dim && 'przytrzymaj: ściemnianie'].filter(Boolean).join(', '), `${q.s.id}, klawisz ${q.nr}`]; };

  // ------------------------------------------------ naciskanie: krótko, przytrzymanie, dwuklik
  let nac = null, czeka = null;
  Ob.wcisnij = q => { nac = { q, a: q.s.kl?.[q.nr], t: performance.now(), dl: false }; };
  Ob.anuluj = () => { nac = null; };
  Ob.wcisniety = () => nac;
  Ob.pusc = () => {
    const n = nac; nac = null; if (!n) return; if (n.q.s.ha) return X.panel(true); if (n.dl) return;
    const kl = n.q.s.id + n.q.nr;
    if (!n.a.dd) return wykonaj(n.a.k);
    if (czeka?.kl === kl) { clearTimeout(czeka.id); czeka = null; return wykonaj(n.a.dd); }
    czeka = { kl, id: setTimeout(() => { czeka = null; wykonaj(n.a.k); X.odswiez(); }, DWA) };
  };
  function trzymanie(dt) {
    if (!nac || nac.q.s.ha || performance.now() - nac.t < DLUGO) return; const { a } = nac;
    if (!nac.dl) { nac.dl = true; if (a.d) return wykonaj(a.d); if (a.dim) { const kl = nac.q.s.id + nac.q.nr, on = a.dim.some(k => Ob.poziom(k) > 0); kierDim[kl] = !on ? 1 : kierDim[kl] === -1 && Ob.poziom(a.dim[0]) < 99 ? 1 : -1; nac.dim = kierDim[kl]; nac.p = a.dim.map(k => Ob.poziom(k)); } else return; }
    if (nac.dim) { a.dim.forEach((k, i) => { nac.p[i] = cl(nac.p[i] + nac.dim * dt * 45, 5, 100); Ob.ustaw(k, nac.p[i]); }); X.komunikat(OB[a.dim[0]].n, proc(a.dim[0])); }
  }

  // ------------------------------------------------ osłony okien
  function oslony() {
    const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(1, 1, 1);
    const alu = podepnij(new THREE.MeshPhysicalMaterial({ color: '#4a4d50', metalness: .5, roughness: .42, side: THREE.DoubleSide })), tk = podepnij(new THREE.MeshPhysicalMaterial({ color: '#55585a', roughness: .8, side: THREE.DoubleSide }));
    for (const [id, o] of Object.entries(SM.oslony)) {
      const q = osl[id] = { ...o, id, a: 0, cel: 0, lam: 0, lamC: 0 };
      if (o.t === 'zaslona') {
        q.pary = [];
        for (const m of partie.filter(m => m.material.name === o.m)) {                            // zasłony z modelu: rozciągane od ściany do środka okna
          const g = new THREE.BufferGeometry(), z = m.geometry.toNonIndexed ? m.geometry : m.geometry, n = z.attributes.position.count, A = new Float32Array(n * 3), v = new THREE.Vector3(); m.updateWorldMatrix(true, false);
          for (let i = 0; i < n; i++) v.fromBufferAttribute(z.attributes.position, i).applyMatrix4(m.matrixWorld).toArray(A, i * 3);
          for (const [k, a] of Object.entries(z.attributes)) if (k !== 'position') g.setAttribute(k, a.clone());
          g.setAttribute('position', new THREE.BufferAttribute(A, 3)); g.setIndex(z.index.clone()); g.computeVertexNormals(); g.computeBoundingSphere();
          { const q = m.userData.glebia; if (q) q.g.index.array.fill(0, q.i0, q.i0 + q.n); }      // zasłona jest ruchoma, więc nie bierze udziału we wstępnym przebiegu głębi
          m.geometry = g; m.position.set(0, 0, 0); m.quaternion.identity(); m.scale.set(1, 1, 1); m.frustumCulled = false; q.pary.push({ g, A: A.slice() });
        }
        if (!q.pary.length) throw new Error('brak zasłony ' + id);
        let x0 = 1e9, x1 = -1e9, z0 = 0, n = 0; for (const { A } of q.pary) for (let i = 0; i < A.length; i += 3) { x0 = Math.min(x0, A[i]); x1 = Math.max(x1, A[i]); z0 += A[i + 2]; n++; } const sr = (x0 + x1) / 2; z0 /= n;
        let l1 = x0, p0 = x1; for (const { A } of q.pary) for (let i = 0; i < A.length; i += 3) A[i] < sr ? l1 = Math.max(l1, A[i]) : p0 = Math.min(p0, A[i]);
        // u: położenie wzdłuż tkaniny (z UV), dzięki temu fałdy po rozciągnięciu nie zachodzą na siebie
        for (const p of q.pary) {
          const uv = p.g.attributes.uv, n = p.A.length / 3, z = [[1e9, -1e9], [1e9, -1e9]]; p.u = new Float32Array(n);
          for (let i = 0; i < n; i++) { const k = p.A[i * 3] < sr ? 0 : 1, a = uv.getX(i); z[k][0] = Math.min(z[k][0], a); z[k][1] = Math.max(z[k][1], a); }
          for (let i = 0; i < n; i++) { const k = p.A[i * 3] < sr ? 0 : 1; p.u[i] = (uv.getX(i) - z[k][0]) / (z[k][1] - z[k][0]); }
        }
        q.rys = () => { const a = q.a, dl = sr + .03 - x0, dp = x1 - sr + .03; for (const { g, A, u } of q.pary) { const B = g.attributes.position.array; for (let i = 0; i < A.length; i += 3) { const t = u[i / 3], c = A[i] < sr ? x0 + dl * t : x1 - dp * (1 - t); B[i] = A[i] + (c - A[i]) * a; B[i + 2] = z0 + (A[i + 2] - z0) * (1 - .35 * a); } g.attributes.position.needsUpdate = true; g.computeVertexNormals(); } };
        q.sw = () => 1 - q.a * (/jadalni/.test(o.m) ? .7 : .86);
      } else {
        const dl = o.b - o.a, sr = (o.a + o.b) / 2, pion = o.os === 'y', H = o.z1 - o.z0, poz = z => pion ? P.set(o.w, z, -sr) : P.set(sr, z, -o.w), gr = new THREE.Group(); scene.add(gr);
        const st = new THREE.Mesh(new THREE.BoxGeometry(pion ? .02 : dl, .03, pion ? dl : .02), alu); gr.add(st);
        if (o.t === 'zaluzja') {
          const n = Math.ceil(H / .072), i = new THREE.InstancedMesh(new THREE.BoxGeometry(pion ? .08 : dl, .0025, pion ? dl : .08), alu, n); i.castShadow = i.receiveShadow = st.castShadow = true; i.frustumCulled = false; gr.add(i);
          q.rys = () => { gr.visible = q.a > .002; const d = H * q.a, k = Math.min(n, Math.ceil(d / .072)), kat = (.5 + q.lam * .95) * -o.zn; Q.setFromAxisAngle(pion ? new THREE.Vector3(0, 0, 1) : new THREE.Vector3(1, 0, 0), pion ? kat : -kat); for (let j = 0; j < k; j++) i.setMatrixAt(j, M4.compose(poz(o.z1 - d + j * .072 + .036), Q, S)); i.count = k; i.instanceMatrix.needsUpdate = true; st.position.copy(poz(o.z1 - d + .012)); };
          q.sw = () => 1 - q.a * o.udzial * (.5 + .45 * q.lam);
        } else {
          const g = new THREE.PlaneGeometry(dl, 1), m = new THREE.Mesh(g, tk); m.castShadow = m.receiveShadow = true; if (pion) m.rotation.y = Math.PI / 2; gr.add(m);
          q.rys = () => { gr.visible = q.a > .002; const d = Math.max(.001, H * q.a); m.scale.y = d; m.position.copy(poz(o.z1 - d / 2)); st.position.copy(poz(o.z1 - d + .012)); };
          q.sw = () => 1 - q.a * .95;
        }
        q.rys();
      }
    }
    const f = SM.folia ?? [10.177, 12.788, -17.35, 3.602, 5.675], sz = Ob.szyba = new THREE.Mesh(new THREE.PlaneGeometry(f[1] - f[0], f[4] - f[3]), podepnij(new THREE.MeshPhysicalMaterial({ color: '#e9edec', roughness: .75, transparent: true, opacity: .93, side: THREE.DoubleSide })));
    sz.position.set((f[0] + f[1]) / 2, (f[3] + f[4]) / 2, -f[2]); sz.visible = false; scene.add(sz);
  }

  // ------------------------------------------------ czujniki obecności; czas gaszenia w spacerze 10 razy krótszy
  function czujniki(dt, pok) {
    if (!Ob.obecnosc) return; const noc = Ob.noc();
    for (const c of CZU) {
      const jest = c.pok === pok, U = noc ? c.noc : c.dzien;
      if (jest && c.t == null) { if (!U || !noc && !BEZ_OKIEN.has(c.pok) && c.pok !== 'schody' && ciemno < .3) continue; for (const [k, p] of Object.entries(U)) obec.set(k, p); c.t = c.czas / 10; zmiana = true; X.komunikat(`Czujnik ${c.id}`, `światło włączone, po wyjściu zgaśnie po ${c.czas} s`); }
      else if (jest) c.t = c.czas / 10;
      else if (c.t != null && (c.t -= dt) <= 0) { c.t = null; for (const k of c.ob) { obec.delete(k); ust.delete(k); } zmiana = true; }
    }
  }
  Ob.wlaczObecnosc = on => { Ob.obecnosc = on; obec.clear(); for (const c of CZU) c.t = null; zmiana = true; };

  // ------------------------------------------------ krok animacji; zwraca { rusz, sondy, koniec }
  Ob.krok = (dt, pok) => {
    if (pok !== jest) { jest = pok; zmiana = true; } czujniki(dt, pok); trzymanie(dt); let rusz = false, sondy = false, koniec = false, cien = false;
    for (const o of Object.values(osl)) {
      if (o.a === o.cel && o.lam === o.lamC) continue;
      const v = dt / 3.2, w = dt / .8; o.a += cl(o.cel - o.a, -v, v); o.lam += cl(o.lamC - o.lam, -w, w); o.rys(); cien = rusz = true; if (o.a === o.cel && o.lam === o.lamC) zmiana = true;
    }
    let ru = false; for (const k of N) { const c = swi(Ob.poziom(k)), r = c - akt[k]; if (!r) continue; const v = dt / .28; akt[k] = Math.abs(r) < .004 ? c : akt[k] + cl(r, -v, v); ru = true; }
    if (cien || zmiana) { for (const p of D.pokoje) Ob.G[p.id] = 1; const L = {}; for (const o of Object.values(osl)) (L[o.pok] ??= []).push(o); for (const [p, O] of Object.entries(L)) { let z = 1, s = 1; for (const o of O) o.t === 'zaluzja' ? z -= 1 - o.sw() : s *= o.sw(); Ob.G[p] = Math.max(.02, z) * s; } if (folia) Ob.G['2.06'] = .85; }
    czekaSondy -= dt; if (zmiana && (czekaSondy <= 0 || !nac)) { zmiana = false; czekaSondy = .25; for (const p of D.pokoje) Ob.F[p.id] = Ob.pokoj(p.id); sondy = true; }
    if (Ob.ru && !ru || Ob.cien && !cien) koniec = true; Ob.ru = ru; Ob.cien = cien;
    return { rusz: rusz || ru || sondy, sondy, koniec, cien };
  };
  Object.assign(Ob, { scena, wykonaj, ruchOsl, podPromieniem, OB, SM });
  stacje(); oslony(); return Ob;
}
