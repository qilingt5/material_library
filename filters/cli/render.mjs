#!/usr/bin/env node
// Batch-renders library assets through filter presets, writing an attribution file next to every output.
//
//   node filters/cli/render.mjs --list
//   node filters/cli/render.mjs --list-filters modern
//   node filters/cli/render.mjs assets/greek/08_roman_greece --preset heritage-parchment --out out/
//   node filters/cli/render.mjs --where login_screen_fit=primary --recommend --login 1920x1080 --out out/login
//   node filters/cli/render.mjs some.jpg --preset innovation-glitch --frames 48 --out out/glitch
//
// Needs the optional packages jpeg-js and pngjs (npm install inside filters/).
import fs from 'node:fs';
import path from 'node:path';
import { applyPreset, listPresets, recommend } from '../presets.js';
import { applyFilter, listFilters, groups } from '../index.js';
import { limitSize, loginLayout } from '../layout.js';
import { drawText } from '../text/index.js';
import { repo, parseArgs, codecs, readCatalog, gatherInputs, credit, fontsFor } from './common.mjs';

const { flags, inputs, where } = parseArgs(process.argv.slice(2));

if (flags.help || flags.h) {
  console.log(`Usage: render.mjs [inputs...] [options]
  inputs            image files or folders (jpg/png); or use --where to select from the catalog
  --preset <id>     preset to apply (see --list)
  --filter <name>   use a single filter instead of a preset; --opts '{"json":1}' for its options
  --recommend       pick the best preset per asset from its catalog metadata
  --where k=v       select catalog rows (repeatable), e.g. --where login_screen_fit=primary --where domain=greek
  --catalog <csv>   catalog path (default assets/catalog.csv)
  --text <string>   letter this on every output (see cli/text.mjs for styles and fonts)
  --text-style <s>  --text-font <id|file.ttf>  --text-position <p>  --text-opts '{"json":1}'
  --text-under      letter before filtering, so the filter affects the lettering too
  --login WxH       fit to a login screen (smart crop/extend + text-safe gradient + contrast check)
  --side <s>        text side for --login: auto|left|right
  --frames N        render N frames for animated presets (frame number is added to the file name)
  --seed N          seed for random presets (default 1)
  --brand <json>    brand colours, e.g. '{"shadow":"#14213d","highlight":"#fca311"}'
  --max N           limit the long side in pixels (default 1600)
  --format jpg|png  output format (default png)   --quality N  jpeg quality (default 90)
  --limit N         process at most N images      --out <dir>  output folder (default out/filtered)
  --list            list presets
  --list-filters [group]  list single filters by movement, optionally one group (${Object.keys(groups).join(', ')})`);
  process.exit(0);
}
if (flags.list) {
  for (const p of listPresets()) console.log(`${p.id.padEnd(22)} ${p.animated ? '[animated] ' : ''}${p.tags.length ? '[' + p.tags.join(',') + '] ' : ''}${p.description}`);
  process.exit(0);
}

if (flags['list-filters']) {
  const g = flags['list-filters'];
  if (g !== true && !groups[g]) { console.error(`Unknown group "${g}". Use ${Object.keys(groups).join(', ')}`); process.exit(1); }
  for (const [id, label] of Object.entries(groups)) if (g === true || g === id) { console.log(`\n${label} [${id}]`); for (const f of listFilters({ group: id, sort: 'year' })) console.log(`  ${f.name.padEnd(22)} ${f.movement}${f.period ? `, ${f.period}` : ''}`); }
  process.exit(0);
}

const { decode, encode } = await codecs(), catalog = readCatalog(flags.catalog), files = gatherInputs(inputs, where, catalog, flags.limit);
if (!flags.preset && !flags.filter && !flags.recommend && !flags.login && !flags.text) { console.error('Choose --preset, --filter, --recommend, --login or --text (see --help).'); process.exit(1); }
let lettering = null;
if (flags.text) {
  const words = String(flags.text).replace(/\\n/g, '\n'), opts = { style: flags['text-style'] || 'plain', position: flags['text-position'] || 'bottom', color: 'auto', ...(flags['text-opts'] ? JSON.parse(flags['text-opts']) : {}) };
  if (opts.style !== 'plain' && opts.color === 'auto') delete opts.color;
  lettering = { words, opts: { ...opts, font: await fontsFor(words, opts.style, flags['text-font']) } };
}
const letter = (img) => drawText(img, lettering.words, lettering.opts);

// ---- render ----
const outDir = path.resolve(flags.out || 'out/filtered'); fs.mkdirSync(outDir, { recursive: true });
const format = (flags.format || 'png').replace('jpeg', 'jpg'), quality = +(flags.quality || 90), maxSide = +(flags.max || 1600), seed = +(flags.seed || 1);
const brand = flags.brand ? JSON.parse(flags.brand) : undefined;
const [lw, lh] = flags.login && typeof flags.login === 'string' ? flags.login.split('x').map(Number) : [0, 0];
const manifest = fs.createWriteStream(path.join(outDir, 'manifest.jsonl'), { flags: 'a' });

let done = 0;
for (const file of files) {
  const row = catalog.of(file), base = path.basename(file).replace(/\.[^.]+$/, '');
  let src;
  try { src = limitSize(decode(file), maxSide); } catch (e) { console.error(`skip ${path.relative(repo, file)}: ${e.message}`); continue; }
  const presetId = flags.recommend ? (recommend(row || {}, { limit: 1, brand: !!brand })[0]?.id || 'login-hero') : flags.preset;
  const label = (flags.filter ? `filter "${flags.filter}"` : presetId ? `preset "${presetId}"` : lw ? 'login layout' : 'lettering') + (lettering && (flags.filter || presetId || lw) ? ' and lettering' : '');
  const animated = presetId && listPresets().find((p) => p.id === presetId)?.animated;
  const frameCount = animated && flags.frames ? +flags.frames : 1;
  for (let f = 0; f < frameCount; f++) {
    if (lettering && flags['text-under'] && f === 0) src = letter(src);
    let img = flags.filter ? applyFilter(flags.filter, src, { ...(flags.opts ? JSON.parse(flags.opts) : {}), frame: f, seed }) : presetId ? applyPreset(presetId, src, { frame: f, seed, brand }) : src;
    let layout = null;
    if (lw && lh) { const L = loginLayout(img, { width: lw, height: lh, side: flags.side || 'auto' }); img = L.image; layout = { side: L.side, fit: L.fit, box: L.box, contrast: L.contrast }; }
    if (lettering && !flags['text-under']) img = letter(img);
    const tag = flags.filter || presetId || (lw ? 'login' : 'text'), suffix = frameCount > 1 ? `_${String(f).padStart(4, '0')}` : '';
    const name = `${base}__${tag}${suffix}`, outFile = path.join(outDir, `${name}.${format}`);
    fs.writeFileSync(outFile, encode(img, format, quality));
    if (f === 0) fs.writeFileSync(path.join(outDir, `${base}__${tag}.credit.txt`), credit(file, row, label));
    manifest.write(JSON.stringify({ output: path.relative(process.cwd(), outFile), source: path.relative(repo, file), preset: presetId || null, filter: flags.filter || null, frame: frameCount > 1 ? f : null, size: [img.width, img.height], layout, license: row?.license || null }) + '\n');
  }
  done++; console.log(`${path.relative(repo, file)} -> ${label}${frameCount > 1 ? ` x${frameCount} frames` : ''}`);
}
manifest.end();
console.log(`\n${done} image(s) written to ${outDir}`);
