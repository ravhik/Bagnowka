// Wątek: jeden obraz → KTX2. Barwa i ORM: ETC1S, mapy normalnych: UASTC (dokładniejsze kierunki). Pamięć podręczna wg sumy treści.
import fs from 'node:fs';
import { parentPort } from 'node:worker_threads';
import sharp from 'sharp';
import { encodeToKTX2 } from 'ktx2-encoder';

parentPort.on('message', async ({ i, plik, cel, rodzaj, bok }) => {
  const imageDecoder = async b => { const q = await sharp(b).resize(bok, bok, { fit: 'fill', withoutEnlargement: true }).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { data: new Uint8Array(q.data), width: q.info.width, height: q.info.height }; };
  const n = rodzaj === 'norm', w = await encodeToKTX2(new Uint8Array(fs.readFileSync(plik)), { isUASTC: n, generateMipmap: true, isNormalMap: n, isPerceptual: rodzaj === 'kolor', isSetKTX2SRGBTransferFunc: rodzaj === 'kolor', qualityLevel: 210, compressionLevel: 2, needSupercompression: n, enableRDO: n, rdoQualityLevel: 1.2, imageDecoder });
  fs.writeFileSync(cel, w); parentPort.postMessage([i, w.length]);
});
