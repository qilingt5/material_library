#!/usr/bin/env node
// Batch-renders library assets through filter presets, writing an attribution file next to every output.
//
//   node filters/cli/render.mjs --list
//   node filters/cli/render.mjs assets/greek/08_roman_greece --preset heritage-parchment --out out/
//   node filters/cli/render.mjs --where login_screen_fit=primary --recommend --login 1920x1080 --out out/login
//   node filters/cli/render.mjs some.jpg --preset innovation-glitch --frames 48 --out out/glitch
//   node filters/cli/render.mjs --chart raincloud --data results.csv --encode '{"group":"arm","value":"score"}' --format svg --out out/charts
//
// Needs the optional packages jpeg-js and pngjs (npm install inside filters/), except for SVG charts.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { applyPreset, listPresets, recommend } from '../presets.js';
import { applyFilter } from '../index.js';
import { limitSize, loginLayout } from '../layout.js';

const here = path.dirname(fileURLToPath(import.meta.url)), repo = path.resolve(here, '..', '..');

// ---- args ----
const argv = process.argv.slice(2), flags = {}, inputs = [];
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a.startsWith('--')) { const k = a.slice(2); const nxt = argv[i + 1]; if (nxt === undefined || nxt.startsWith('--')) flags[k] = true; else { flags[k] = nxt; i++; } }
  else inputs.push(a);
}
const WHERE = argv.reduce((acc, a, i) => (a === '--where' ? [...acc, argv[i + 1]] : acc), []);

if (flags.help || flags.h) {
  console.log(`Usage: render.mjs [inputs...] [options]
  inputs            image files or folders (jpg/png); or use --where to select from the catalog
  --preset <id>     preset to apply (see --list)
  --filter <name>   use a single filter instead of a preset; --opts '{"json":1}' for its options
  --recommend       pick the best preset per asset from its catalog metadata
  --where k=v       select catalog rows (repeatable), e.g. --where login_screen_fit=primary --where domain=greek
  --catalog <csv>   catalog path (default assets/catalog.csv)
  --login WxH       fit to a login screen (smart crop/extend + text-safe gradient + contrast check)
  --side <s>        text side for --login: auto|left|right
  --frames N        render N frames for animated presets (frame number is added to the file name)
  --seed N          seed for random presets (default 1)
  --brand <json>    brand colours, e.g. '{"shadow":"#14213d","highlight":"#fca311"}'
  --max N           limit the long side in pixels (default 1600)
  --format jpg|png  output format (default png)   --quality N  jpeg quality (default 90)
  --limit N         process at most N images      --out <dir>  output folder (default out/filtered)
  --list            list presets

Charts (drawn from data instead of a picture):
  --list-charts     list chart types and the question each one answers
  --chart <type>    draw a chart from --data, or --chart figure.json holding { type, data, options } or { panels: [...], options }
  --data <file>     JSON in the chart's data format, or CSV with one row per observation
  --encode <json>   which CSV columns to use, e.g. '{"group":"arm","value":"score"}'
  --opts <json>     chart options, e.g. '{"title":"...","yLabel":"Rate (s^{-1})","size":"single","theme":"dark"}'
  --sample          use simulated sample data; --chart all --sample draws every sample
  --format svg      editable vector file (add --outlines to turn text into shapes, --physical for size in mm)
  --dpi N           png/jpg resolution at the printed size (default 300); --preset or --filter (with --filter-opts) also work on the result`);
  process.exit(0);
}
if (flags.list) {
  for (const p of listPresets()) console.log(`${p.id.padEnd(22)} ${p.animated ? '[animated] ' : ''}${p.tags.length ? '[' + p.tags.join(',') + '] ' : ''}${p.description}`);
  process.exit(0);
}

if (flags['list-charts']) {
  for (const c of (await import('../charts/index.js')).listCharts()) console.log(`${c.name.padEnd(16)} [${c.theme}] ${c.question}`);
  process.exit(0);
}

// ---- codecs (optional deps) ----
const vectorOnly = flags.chart && flags.format === 'svg' && !flags.filter && !flags.preset;
let jpeg, PNG;
try { jpeg = (await import('jpeg-js')).default; PNG = (await import('pngjs')).PNG; }
catch { if (!vectorOnly) { console.error('Missing packages. Run: cd filters && npm install'); process.exit(1); } }
const decode = (file) => {
  const buf = fs.readFileSync(file), ext = path.extname(file).toLowerCase();
  if (ext === '.png') { const p = PNG.sync.read(buf); return { width: p.width, height: p.height, data: new Uint8ClampedArray(p.data) }; }
  const j = jpeg.decode(buf, { useTArray: true, formatAsRGBA: true, maxMemoryUsageInMB: 1024 });
  return { width: j.width, height: j.height, data: new Uint8ClampedArray(j.data) };
};
const encode = (img, format, quality) => {
  const data = Buffer.from(img.data.buffer, img.data.byteOffset, img.data.byteLength);
  if (format === 'jpg') return jpeg.encode({ data, width: img.width, height: img.height }, quality).data;
  const p = new PNG({ width: img.width, height: img.height }); data.copy(p.data); return PNG.sync.write(p);
};

// ---- charts ----
if (flags.chart) {
  try { await renderCharts(); process.exit(0); } catch (e) { console.error(`Chart failed: ${e.message}`); process.exit(1); }
}
async function renderCharts() {
  const C = await import('../charts/index.js'), fmt = (flags.format || 'png').replace('jpeg', 'jpg'), out = path.resolve(flags.out || 'out/charts'), opts = flags.opts ? JSON.parse(flags.opts) : {}, restyle = flags.filter || flags.preset;
  if (flags.chart === true) throw new Error('name a chart type or a .json file. See --list-charts.'); if (fmt === 'svg' && restyle) throw new Error('a filter works on pixels, so its result cannot be SVG. Use --format png.'); if (!['svg', 'png', 'jpg'].includes(fmt)) throw new Error(`unknown format "${fmt}". Use svg, png or jpg.`);
  const load = (file, type, encode, dir = '.') => { const f = path.resolve(dir, file), text = fs.readFileSync(f, 'utf8'); if (!/\.csv$/i.test(f)) return JSON.parse(text); const d = C.fromTable(type, C.parseCSV(text), encode); if (d.dropped) console.warn(`  note: ${d.dropped} row(s) with missing values were left out of ${path.basename(f)}`); return d; };
  const jobs = [];
  if (/\.json$/i.test(flags.chart)) { const spec = JSON.parse(fs.readFileSync(flags.chart, 'utf8')), dir = path.dirname(flags.chart), fill = (p) => ({ ...p, data: typeof p.data === 'string' ? load(p.data, p.type, p.encode, dir) : p.data }), name = path.basename(flags.chart).replace(/\.json$/i, ''), o = { ...spec.options, ...opts }; jobs.push([name, () => (spec.panels ? C.drawPanels(spec.panels.map(fill), o) : C.drawChart(spec.type, fill(spec).data, o))]); }
  else if (flags.sample) { const names = flags.chart === 'all' ? Object.keys(C.samples) : [flags.chart]; for (const n of names) { const q = C.samples[n]; if (!q) throw new Error(`no sample "${n}". Samples: ${Object.keys(C.samples).join(', ')}`); jobs.push([n, () => C.drawChart(q.type, q.data, { ...q.options, ...opts, note: [opts.note, q.options.note].filter(Boolean).join(' ') })]); } }
  else { if (!flags.data || flags.data === true) throw new Error('give --data <file.json|file.csv>, or --sample to try it with simulated data.'); const data = load(flags.data, flags.chart, flags.encode ? JSON.parse(flags.encode) : undefined); jobs.push([`${path.basename(flags.data).replace(/\.[^.]+$/, '')}_${flags.chart}`, () => C.drawChart(flags.chart, data, opts)]); }
  fs.mkdirSync(out, { recursive: true });
  for (const [name, make] of jobs) {
    const c = make(), file = path.join(out, `${name}${restyle ? '__' + restyle : ''}.${fmt}`);
    if (fmt === 'svg') fs.writeFileSync(file, c.toSVG({ outlines: !!flags.outlines, physical: !!flags.physical }));
    else { let img = c.toImage({ dpi: +(flags.dpi || 300) }); if (flags.filter) img = applyFilter(flags.filter, img, flags['filter-opts'] ? JSON.parse(flags['filter-opts']) : {}); else if (flags.preset) img = applyPreset(flags.preset, img, { seed: +(flags.seed || 1) }); fs.writeFileSync(file, encode(img, fmt, +(flags.quality || 92))); }
    console.log(path.relative(process.cwd(), file)); for (const w of c.warnings) console.warn(`  check: ${w}`);
  }
}

// ---- catalog ----
function parseCsv(text) {
  const rows = []; let row = [], cur = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
    else if (c === '"') q = true; else if (c === ',') { row.push(cur); cur = ''; }
    else if (c === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; } else if (c !== '\r') cur += c;
  }
  if (cur || row.length) { row.push(cur); rows.push(row); }
  const head = rows.shift();
  return rows.filter((r) => r.length === head.length).map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}
const catalogPath = path.resolve(flags.catalog || path.join(repo, 'assets', 'catalog.csv'));
const catalog = fs.existsSync(catalogPath) ? parseCsv(fs.readFileSync(catalogPath, 'utf8')) : [];
const byFile = new Map(catalog.map((r) => [path.resolve(path.dirname(catalogPath), r.file), r]));

// ---- gather inputs ----
const IMG = /\.(jpe?g|png)$/i;
const walk = (p) => (fs.statSync(p).isDirectory() ? fs.readdirSync(p).sort().flatMap((n) => walk(path.join(p, n))) : IMG.test(p) ? [path.resolve(p)] : []);
let files = inputs.flatMap(walk);
if (WHERE.length) {
  const conds = WHERE.map((w) => w.split('='));
  const hit = catalog.filter((r) => conds.every(([k, v]) => (r[k] || '').split(';').includes(v) || r[k] === v)).map((r) => path.resolve(path.dirname(catalogPath), r.file));
  files = inputs.length ? files.filter((f) => hit.includes(f)) : hit;
}
if (flags.limit) files = files.slice(0, +flags.limit);
if (!files.length) { console.error('No input images. Give files/folders or --where.'); process.exit(1); }
if (!flags.preset && !flags.filter && !flags.recommend && !flags.login) { console.error('Choose --preset, --filter, --recommend or --login (see --help).'); process.exit(1); }

// ---- render ----
const outDir = path.resolve(flags.out || 'out/filtered'); fs.mkdirSync(outDir, { recursive: true });
const format = (flags.format || 'png').replace('jpeg', 'jpg'), quality = +(flags.quality || 90), maxSide = +(flags.max || 1600), seed = +(flags.seed || 1);
const brand = flags.brand ? JSON.parse(flags.brand) : undefined;
const [lw, lh] = flags.login && typeof flags.login === 'string' ? flags.login.split('x').map(Number) : [0, 0];
const attributionNeeded = (lic) => /BY/i.test(lic || '') && !/CC0|public domain/i.test(lic || '');
const manifest = fs.createWriteStream(path.join(outDir, 'manifest.jsonl'), { flags: 'a' });

const credit = (file, row, label) => {
  const rel = path.relative(repo, file);
  const lic = row?.license || 'unknown (check assets/ATTRIBUTION.md)', share = /SA/i.test(lic) && attributionNeeded(lic);
  return [
    `Source asset: ${rel}`, row?.commons_title ? `Title: ${row.commons_title}` : '', `Author / credit: ${row?.author || 'see assets/ATTRIBUTION.md'}`,
    `Licence: ${lic}`, row?.source_page ? `Source page: ${row.source_page}` : '',
    `Modified: yes — processed with ${label} (material-library filters).`,
    attributionNeeded(lic) ? `Attribution REQUIRED: credit the author and licence above and indicate that the image was modified.${share ? ' Share-alike: publish the result under the same licence.' : ''}` : 'Attribution not legally required (CC0 / public domain); crediting the source is still good practice.',
  ].filter(Boolean).join('\n') + '\n';
};

let done = 0;
for (const file of files) {
  const row = byFile.get(file), base = path.basename(file).replace(/\.[^.]+$/, '');
  let src;
  try { src = limitSize(decode(file), maxSide); } catch (e) { console.error(`skip ${path.relative(repo, file)}: ${e.message}`); continue; }
  const presetId = flags.recommend ? (recommend(row || {}, { limit: 1, brand: !!brand })[0]?.id || 'login-hero') : flags.preset;
  const label = flags.filter ? `filter "${flags.filter}"` : presetId ? `preset "${presetId}"` : 'login layout';
  const animated = presetId && listPresets().find((p) => p.id === presetId)?.animated;
  const frameCount = animated && flags.frames ? +flags.frames : 1;
  for (let f = 0; f < frameCount; f++) {
    let img = flags.filter ? applyFilter(flags.filter, src, { ...(flags.opts ? JSON.parse(flags.opts) : {}), frame: f, seed }) : presetId ? applyPreset(presetId, src, { frame: f, seed, brand }) : src;
    let layout = null;
    if (lw && lh) { const L = loginLayout(img, { width: lw, height: lh, side: flags.side || 'auto' }); img = L.image; layout = { side: L.side, fit: L.fit, box: L.box, contrast: L.contrast }; }
    const tag = flags.filter || presetId || 'login', suffix = frameCount > 1 ? `_${String(f).padStart(4, '0')}` : '';
    const name = `${base}__${tag}${suffix}`, outFile = path.join(outDir, `${name}.${format}`);
    fs.writeFileSync(outFile, encode(img, format, quality));
    if (f === 0) fs.writeFileSync(path.join(outDir, `${base}__${tag}.credit.txt`), credit(file, row, label));
    manifest.write(JSON.stringify({ output: path.relative(process.cwd(), outFile), source: path.relative(repo, file), preset: presetId || null, filter: flags.filter || null, frame: frameCount > 1 ? f : null, size: [img.width, img.height], layout, license: row?.license || null }) + '\n');
  }
  done++; console.log(`${path.relative(repo, file)} -> ${label}${frameCount > 1 ? ` x${frameCount} frames` : ''}`);
}
manifest.end();
console.log(`\n${done} image(s) written to ${outDir}`);
