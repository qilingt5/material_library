// "The same hill": one Sisyphus picture passed through the library's own filters, in date order.
// usage: node tools/sisyphus_series.mjs base.svg outDir size [filter,filter,...]      (four worker threads; writes <year>-<filter>.webp and series.json)
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { fileURLToPath } from 'node:url';
import { applyFilter, catalog } from '../filters/index.js';
export const PICK = ['cavePainting', 'egyptianRelief', 'fresco', 'byzantineIcon', 'inkWash', 'illuminatedManuscript', 'papercut', 'persianMiniature', 'woodcut', 'tenebrism', 'etching', 'ukiyoe', 'cyanotype', 'impressionism', 'postImpressionism', 'artNouveau', 'expressionism', 'cubism', 'constructivism', 'artDeco', 'gouacheCutout', 'popArt', 'opArt', 'vaporwave'];
const OPT = {};       // per-filter options, if a look needs tuning
if (!isMainThread) {
  parentPort.on('message', ({ name, img }) => { const t = Date.now(), r = applyFilter(name, { ...img, data: new Uint8ClampedArray(img.data) }, OPT[name] || {}); parentPort.postMessage({ name, width: r.width, height: r.height, data: r.data, ms: Date.now() - t }); });
} else {
  const [svgFile, out, size, only] = process.argv.slice(2), S = +size, names = only ? only.split(',') : PICK; fs.mkdirSync(out, { recursive: true });
  const { chromium } = createRequire(import.meta.url)('playwright'), b = await chromium.launch(), p = await b.newPage(); await p.setContent('<canvas></canvas>');
  const px = await p.evaluate(async ([src, S]) => { const im = new Image(); im.src = 'data:image/svg+xml;base64,' + src; await im.decode(); const c = document.querySelector('canvas'); c.width = c.height = S; const x = c.getContext('2d'); x.drawImage(im, 0, 0, S, S); const d = x.getImageData(0, 0, S, S).data; let s = ''; for (let i = 0; i < d.length; i += 32768) s += String.fromCharCode(...d.subarray(i, i + 32768)); return btoa(s); }, [fs.readFileSync(svgFile).toString('base64'), S]);
  const img = { width: S, height: S, data: new Uint8ClampedArray(Buffer.from(px, 'base64')) }, queue = [...names], rows = [];
  const save = async r => { const c = catalog[r.name], file = `${String(names.indexOf(r.name) + 1).padStart(2, '0')}-${r.name}.webp`;
    const d = await p.evaluate(([s, w, h]) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const b = atob(s), a = new Uint8ClampedArray(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); c.getContext('2d').putImageData(new ImageData(a, w, h), 0, 0); return c.toDataURL('image/webp', 0.84); }, [Buffer.from(r.data).toString('base64'), r.width, r.height]);
    fs.writeFileSync(path.join(out, file), Buffer.from(d.split(',')[1], 'base64')); rows.push({ file, filter: r.name, movement: c.movement, period: c.period, year: c.year, options: OPT[r.name] || {}, width: r.width, height: r.height }); };
  await Promise.all([0, 1, 2, 3].map(() => new Promise((ok, no) => { const w = new Worker(fileURLToPath(import.meta.url), { workerData: 1 }); const next = () => { const n = queue.shift(); if (n) w.postMessage({ name: n, img }); else w.terminate().then(ok); }; w.on('message', async r => { await save(r); next(); }); w.on('error', no); next(); })));
  rows.sort((a, b) => names.indexOf(a.filter) - names.indexOf(b.filter)); fs.writeFileSync(path.join(out, 'series.json'), JSON.stringify(rows, null, 1)); await b.close(); console.log('rendered', rows.length);
}
