#!/usr/bin/env node
// Makes poster sets from the constructivist template family: plans recipes, renders, checks, names and logs them.
//
//   node filters/cli/poster-set.mjs logo.png --count 8 --out out/posters --sheet
//   node filters/cli/poster-set.mjs photos/ --template g02-c05,wedge-pink-ground --size 1200x1500
//   node filters/cli/poster-set.mjs logo.png --family geometry            one family, everything else held
//   node filters/cli/poster-set.mjs --replay out/posters/session.json     the same pictures again, verified
//
// File names: <subject>-<picture id>__<recipe>__<size>.png. session.json in the output folder prevents repeats between runs.
import fs from 'node:fs';
import path from 'node:path';
import { axes, recipeId, parseRecipe, describeRecipe, renderTemplate, analyzeSubject, onSitePalette, palettes, subjectTypes, VERSION } from '../templates/constructivist.js';
import { createSession, renderSet, pictureId, LIMITS } from '../templates/check.js';
import { limitSize, scale } from '../layout.js';
import { repo, parseArgs, codecs, readCatalog, gatherInputs, credit, label } from './common.mjs';

const { flags, inputs, where } = parseArgs(process.argv.slice(2)), KNOWN = 'help h list count seed template family fix size as out format quality sheet where catalog limit replay fresh check allow-off-palette'.split(' ');
const fail = (m) => { console.error(m); process.exit(1); };
const unknown = Object.keys(flags).filter((k) => !KNOWN.includes(k)); if (unknown.length) fail(`Unknown option --${unknown.join(', --')} (see --help)`);

if (flags.help || flags.h) {
  console.log(`Usage: poster-set.mjs [inputs...] [options]
  inputs               jpg/png files or folders, or --where key=value for catalog rows. Transparent png gives the cleanest outline
  --count N            posters per subject (default 8)
  --seed N             another plan and another ink grain; the same number always gives the same set (default 1)
  --template a,b       exact recipes instead of a plan, by id or name: g02-c05-t03-p04, wedge, wedge-black-ground
  --family a,b         only vary these: ${Object.keys(axes).join(', ')}; the others keep the baseline
  --fix a,b            hold these values while the rest varies, e.g. --fix p01
  --size WxH           default 1200x1200
  --as type            subject type instead of automatic: ${Object.keys(subjectTypes).join(', ')}
  --out dir            default out/posters     --format png|jpg     --quality N
  --sheet              also write one contact sheet per subject
  --fresh              ignore an existing session.json (it is kept as session.previous.json)
  --replay file        render everything in a session again and compare
  --allow-off-palette  permit the palettes outside the four site colours (${Object.keys(palettes).filter((p) => palettes[p].offPalette).join(', ')})
  --list               all templates`);
  process.exit(0);
}
if (flags.list) { for (const [a, set] of Object.entries(axes)) { console.log(`\n${a}`); for (const [id, v] of Object.entries(set)) console.log(`  ${id}  ${v.name.padEnd(17)} ${v.label}${v.offPalette ? '  [outside the site palette]' : ''}`); } process.exit(0); }

const { decode, encode } = await codecs(), allowOffPalette = !!flags['allow-off-palette'], WORK = 1600;
const read = (file) => limitSize(decode(file), WORK);

if (flags.replay) {
  const file = path.resolve(flags.replay), saved = JSON.parse(fs.readFileSync(file, 'utf8')); let bad = 0; const cache = {};
  if (saved.version !== VERSION) console.log(`Note: made with template version ${saved.version}, this is version ${VERSION}; pictures may differ.`);
  for (const e of saved.entries) {
    const src = path.resolve(repo, e.source); if (!fs.existsSync(src)) { bad++; console.log(`MISSING  ${e.source}`); continue; }
    const c = cache[src + e.type] ??= (() => { const img = read(src); return { id: pictureId(img), sub: analyzeSubject(img, { as: e.type }) }; })(), [width, height] = e.size.split('x').map(Number);
    const out = renderTemplate(c.sub, e.recipe, { width, height, allowOffPalette: true }), same = pictureId(out.image) === e.pixels; if (!same) bad++;
    console.log(`${same ? 'same     ' : c.id !== e.subject ? 'SOURCE CHANGED ' : 'DIFFERENT'} ${e.file}`);
    if (flags.out) { fs.mkdirSync(flags.out, { recursive: true }); fs.writeFileSync(path.join(flags.out, e.file), encode(out.image, path.extname(e.file).slice(1), +(flags.quality || 92))); }
  }
  console.log(`\n${saved.entries.length - bad} of ${saved.entries.length} identical`); process.exit(bad ? 1 : 0);
}

const catalog = readCatalog(flags.catalog), files = gatherInputs(inputs, where, catalog, flags.limit), [width, height] = String(flags.size || '1200x1200').split('x').map(Number), format = String(flags.format || 'png').replace('jpeg', 'jpg'), quality = +(flags.quality || 92), seed = +(flags.seed || 1), count = +(flags.count || 8);
if (!(width >= 200 && height >= 200)) fail('--size must look like 1200x1500, at least 200 each way'); if (!['png', 'jpg'].includes(format)) fail('--format is png or jpg'); if (!(count >= 1 && seed >= 1)) fail('--count and --seed must be 1 or more');
let templates = null, vary, fixed = {};
try {
  if (flags.template) { templates = String(flags.template).split(',').map((t) => recipeId(parseRecipe(t, { seed: 51 + seed }))); if (!allowOffPalette) for (const t of templates) { const p = palettes[parseRecipe(t).palette]; if (!onSitePalette(p.colors)) fail(`${p.name} is outside the four site colours. Add --allow-off-palette to use it.`); } }
  if (flags.family) { vary = String(flags.family).split(','); for (const v of vary) if (!axes[v]) fail(`Unknown family "${v}". Use ${Object.keys(axes).join(', ')}`); }
  for (const f of flags.fix ? String(flags.fix).split(',') : []) { const r = parseRecipe(f), axis = Object.keys(axes).find((a) => f in axes[a] || Object.values(axes[a]).some((v) => v.name === f)); fixed[axis] = r[axis]; }
} catch (e) { fail(e.message); }

const outDir = path.resolve(flags.out || 'out/posters'), sessionFile = path.join(outDir, 'session.json'); fs.mkdirSync(outDir, { recursive: true });
if (flags.fresh && fs.existsSync(sessionFile)) fs.renameSync(sessionFile, path.join(outDir, 'session.previous.json'));
const session = createSession(fs.existsSync(sessionFile) ? JSON.parse(fs.readFileSync(sessionFile, 'utf8')) : null);
const save = () => { const j = session.toJSON(); fs.writeFileSync(sessionFile, `{"family":"${j.family}","version":${j.version},"entries":[\n${j.entries.map((e) => JSON.stringify(e)).join(',\n')}\n]}\n`); };
const slug = (f) => path.basename(f).replace(/\.[^.]+$/, '').toLowerCase().normalize('NFKC').replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'subject';

let total = 0, warned = 0; const seen = new Map();
for (const file of files) {
  const rel = label(file); let img; try { img = read(file); } catch (e) { console.error(`skip ${rel}: ${e.message}`); continue; }
  const id = pictureId(img), name = `${slug(file)}-${id.slice(0, 6)}`, made = []; let type = null;
  if (seen.has(id)) { console.log(`skip ${rel}: same picture as ${seen.get(id)}`); continue; } seen.set(id, rel);
  for (const r of renderSet(img, { count, seed, vary, fixed, templates, allowOffPalette, width, height, as: flags.as || null, session, subjectId: id })) {
    if (r.rejected) { console.log(`  replaced ${r.rejected}: ${r.why}`); continue; }
    const base = `${name}__${r.id}__${width}x${height}`, outFile = `${base}.${format}`;
    if (!type) { type = r.subject.type; console.log(`${rel}: ${subjectTypes[type].label} (${r.subject.how})`); }
    fs.writeFileSync(path.join(outDir, outFile), encode(r.image, format, quality)); fs.writeFileSync(path.join(outDir, `${base}.credit.txt`), credit(file, catalog.of(file), `poster template ${r.id} (${describeRecipe(r.recipe)})`));
    const e = session.entries.at(-1), sig = e.signature; delete e.signature; Object.assign(e, { file: outFile, source: rel, type, look: describeRecipe(r.recipe), distance: r.distance, checks: r.checks.measures, problems: r.checks.problems, pixels: pictureId(r.image), signature: sig }); save();
    made.push(r.image); total++; if (r.checks.problems.length) warned++;
    console.log(`  ${outFile}  ${describeRecipe(r.recipe)}${r.distance === null ? '' : `  difference ${r.distance}`}${r.checks.problems.length ? `  CHECK: ${r.checks.problems.join('; ')}` : ''}`);
  }
  if (!templates && made.length < count) console.log(`  only ${made.length} of ${count}: no further recipe passed the checks and differed enough from the others (at least ${vary?.join() === 'texture' ? LIMITS.surface : LIMITS.distance}). Let more families vary.`);
  if (flags.sheet && made.length) {
    const cols = Math.min(4, made.length), W = 400, H = Math.round(W * height / width), gap = 12, rows = Math.ceil(made.length / cols), sheet = { width: cols * (W + gap) + gap, height: rows * (H + gap) + gap }; sheet.data = new Uint8ClampedArray(sheet.width * sheet.height * 4).fill(255);
    made.forEach((m, k) => { const s = scale(m, W, H), x0 = gap + (k % cols) * (W + gap), y0 = gap + Math.floor(k / cols) * (H + gap); for (let y = 0; y < H; y++) sheet.data.set(s.data.subarray(y * W * 4, (y + 1) * W * 4), ((y0 + y) * sheet.width + x0) * 4); });
    fs.writeFileSync(path.join(outDir, `${name}__sheet-seed${seed}__${width}x${height}.jpg`), encode(sheet, 'jpg', 88));
  }
}
console.log(`\n${total} poster(s) in ${path.relative(process.cwd(), outDir) || '.'}${warned ? `, ${warned} with a failed check (see CHECK above)` : total ? ', all checks passed' : ''}. Session: ${session.entries.length} entries.`);
