// Składa jeden samodzielny plik HTML (three.js, siatki i dane w środku, bez pobierania z sieci).
import fs from 'node:fs';
import { gzipSync } from 'node:zlib';
import { build } from 'esbuild';

const B = new URL('../../_build/spacer3d/', import.meta.url), J = f => JSON.parse(fs.readFileSync(new URL(f, B)));
const CEL = new URL('../../../02_Kondygnacje/Spacer_3D/', import.meta.url);
const dom = J('dom.json'), og = J('ogrod.json'), pa = J('paczka.json');
const r3 = (k, v) => typeof v === 'number' ? Math.round(v * 1e3) / 1e3 : v;
for (const k of ['el', 'kolizje', 'dzialka', 'sceny']) delete og[k];
const rury = [...dom.rury, ...og.rury]; delete og.rury;
const D = { opis: pa.opis, elementy: pa.elementy, rury, punkty: dom.punkty, pokoje: dom.pokoje, chod: dom.chod, ogrod: og };
const gz = b => gzipSync(b, { level: 9 }).toString('base64');
const js = (await build({ entryPoints: [new URL('app/app.js', import.meta.url).pathname.replace(/^\/(\w:)/, '$1')], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, legalComments: 'inline', loader: {} })).outputFiles[0].text.replace(/<\/script/g, '<\\/script');
const cz = { DJ: gz(JSON.stringify(D, r3)), DH: gz(fs.readFileSync(new URL('chod.bin', B))), DB: gz(fs.readFileSync(new URL('paczka.bin', B))), JS: js };
const html = fs.readFileSync(new URL('app/szablon.html', import.meta.url), 'utf8').replace(/%%(\w+)%%/g, (_, k) => cz[k]);
fs.mkdirSync(CEL, { recursive: true });
fs.writeFileSync(new URL('Bagnowka_Spacer_3D.html', CEL), html);
console.log('HTML', (html.length / 1e6).toFixed(2), 'MB', Object.fromEntries(Object.entries(cz).map(([k, v]) => [k, (v.length / 1e6).toFixed(2)])));
