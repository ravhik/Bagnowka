// Wątek roboczy: liczy piksele jednej tekstury.
import { policz } from './piksele.js';
onmessage = e => { const r = policz(e.data); postMessage(r, r.map(a => a.buffer)); };
