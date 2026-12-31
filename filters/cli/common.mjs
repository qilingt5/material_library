// Shared by the command-line tools: reading and writing pictures, finding inputs, the catalog, and credit lines.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');

export function parseArgs(argv) {
  const flags = {}, inputs = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) { const k = a.slice(2); const nxt = argv[i + 1]; if (nxt === undefined || nxt.startsWith('--')) flags[k] = true; else { flags[k] = nxt; i++; } }
    else inputs.push(a);
  }
  return { flags, inputs, where: argv.reduce((acc, a, i) => (a === '--where' ? [...acc, argv[i + 1]] : acc), []) };
}

/** { decode(file), encode(img, 'png' | 'jpg', quality) }; needs the optional packages jpeg-js and pngjs. */
export async function codecs() {
  let jpeg, PNG;
  try { jpeg = (await import('jpeg-js')).default; PNG = (await import('pngjs')).PNG; }
  catch { console.error('Missing packages. Run: cd filters && npm install'); process.exit(1); }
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
  return { decode, encode };
}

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

/** { rows, of(file) } for a catalog csv (default assets/catalog.csv). */
export function readCatalog(file) {
  const csv = path.resolve(file || path.join(repo, 'assets', 'catalog.csv')), rows = fs.existsSync(csv) ? parseCsv(fs.readFileSync(csv, 'utf8')) : [], byFile = new Map(rows.map((r) => [path.resolve(path.dirname(csv), r.file), r]));
  return { rows, of: (f) => byFile.get(f), path: (r) => path.resolve(path.dirname(csv), r.file) };
}

/** Files and folders, or catalog rows chosen with --where key=value. */
export function gatherInputs(inputs, where, catalog, limit) {
  const IMG = /\.(jpe?g|png)$/i, walk = (p) => (fs.statSync(p).isDirectory() ? fs.readdirSync(p).sort().flatMap((n) => walk(path.join(p, n))) : IMG.test(p) ? [path.resolve(p)] : []);
  let files = inputs.flatMap(walk);
  if (where.length) {
    const conds = where.map((w) => w.split('=')), hit = catalog.rows.filter((r) => conds.every(([k, v]) => (r[k] || '').split(';').includes(v) || r[k] === v)).map(catalog.path);
    files = inputs.length ? files.filter((f) => hit.includes(f)) : hit;
  }
  if (limit) files = files.slice(0, +limit);
  if (!files.length) { console.error('No input images. Give jpg/png files or folders, or --where.'); process.exit(1); }
  return files;
}

/** --font takes bundled ids or font files (comma separated); files are loaded and replaced by the parsed font. */
export async function fontsFor(text, style, spec) {
  const { prepareFonts, loadFont, bundledFonts } = await import('../text/index.js');
  const font = spec ? String(spec).split(',').map((f) => {
    if (bundledFonts[f]) return f;
    if (!fs.existsSync(f)) throw new Error(`No bundled font or font file called "${f}" (see text.mjs --list-fonts)`);
    return loadFont(fs.readFileSync(f));
  }) : null;
  return prepareFonts(text, { style, font });
}

/** Path as written into logs and credits: relative inside this library, absolute outside it. */
export const label = (file) => { const r = path.relative(repo, file); return r.startsWith('..') || path.isAbsolute(r) ? path.resolve(file) : r; };

const attributionNeeded = (lic) => /BY/i.test(lic || '') && !/CC0|public domain/i.test(lic || '');
/** Text of the .credit.txt that goes next to every output. */
export function credit(file, row, made) {
  const lic = row?.license || '', share = /SA/i.test(lic) && attributionNeeded(lic);
  return [
    `Source asset: ${label(file)}`, row?.commons_title ? `Title: ${row.commons_title}` : '', `Author / credit: ${row?.author || 'not in the catalog'}`,
    `Licence: ${lic || 'unknown'}`, row?.source_page ? `Source page: ${row.source_page}` : '',
    `Modified: yes — processed with ${made} (material-library filters).`,
    !lic ? 'Licence not known: this picture is not in the catalog. Check its terms (assets/ATTRIBUTION.md for library files) before publishing.' : attributionNeeded(lic) ? `Attribution REQUIRED: credit the author and licence above and indicate that the image was modified.${share ? ' Share-alike: publish the result under the same licence.' : ''}` : 'Attribution not legally required (CC0 / public domain); crediting the source is still good practice.',
  ].filter(Boolean).join('\n') + '\n';
}
