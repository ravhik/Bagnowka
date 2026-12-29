// Składa jeden samodzielny plik HTML (three.js, siatki i dane w środku, bez pobierania z sieci).
import fs from 'node:fs';
import { gzipSync } from 'node:zlib';
import { build } from 'esbuild';

const B = new URL('../../_build/spacer3d/', import.meta.url), J = f => JSON.parse(fs.readFileSync(new URL(f, B)));
const CEL = process.env.SPACER_CEL ? new URL(`${process.env.SPACER_CEL}/`, B) : new URL('../../../02_Kondygnacje/Spacer_3D/', import.meta.url);
const dom = J('dom.json'), og = J('ogrod.json'), pa = J('paczka.json');
const r3 = (k, v) => typeof v === 'number' ? Math.round(v * 1e3) / 1e3 : v;
for (const k of ['el', 'kolizje', 'dzialka', 'sceny']) delete og[k];
const rury = [...dom.rury, ...og.rury]; delete og.rury;
const D = { opis: pa.opis, elementy: pa.elementy, okna: pa.okna, zawiasy: pa.zawiasy, gi: J('gi.json'), lm: J('paczki.json').lm, smart: J('smart.json'), rury, punkty: dom.punkty, pokoje: dom.pokoje, chod: dom.chod, ogrod: og };
const gz = b => gzipSync(b, { level: 9 }).toString('base64');
// n8ao ma też wariant dla biblioteki „postprocessing”, tu nieużywany: podstawiony pusty moduł
const bezPP = { name: 'bez-pp', setup(b) { b.onResolve({ filter: /^postprocessing$/ }, () => ({ path: 'pp', namespace: 'pusty' })); b.onLoad({ filter: /.*/, namespace: 'pusty' }, () => ({ contents: 'export class Pass {}' })); } };
const paczkaJs = async p => (await build({ entryPoints: [new URL(p, import.meta.url).pathname.replace(/^\/(\w:)/, '$1')], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, legalComments: 'inline', plugins: [bezPP] })).outputFiles[0].text.replace(/<\/script/g, '<\\/script');
const js = await paczkaJs('app/app.js'), jw = await paczkaJs('app/tekstury_w.js');
const cz = { DJ: gz(JSON.stringify(D, r3)), DH: gz(fs.readFileSync(new URL('chod.bin', B))), DB: gz(fs.readFileSync(new URL('paczka.bin', B))), DG: gz(fs.readFileSync(new URL('gi.bin', B))), JW: jw, JS: js };
const html = fs.readFileSync(new URL('app/szablon.html', import.meta.url), 'utf8').replace(/%%(\w+)%%/g, (_, k) => cz[k]);
fs.mkdirSync(CEL, { recursive: true });
fs.writeFileSync(new URL('Bagnowka_Spacer_3D.html', CEL), html);
console.log('HTML', (html.length / 1e6).toFixed(2), 'MB', Object.fromEntries(Object.entries(cz).map(([k, v]) => [k, (v.length / 1e6).toFixed(2)])));
