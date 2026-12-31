#!/usr/bin/env node
// Builds TEMPLATES-GALLERY.md: every value of every axis on one subject, and a planned set for each kind of subject.
//   node filters/cli/template-gallery.mjs
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { axes, describeRecipe, renderTemplate, analyzeSubject, subjectTypes } from '../templates/constructivist.js';
import { renderSet } from '../templates/check.js';
import { crop, limitSize, scale } from '../layout.js';
import { repo, codecs } from './common.mjs';

const self = fileURLToPath(import.meta.url), root = path.join(repo, 'filters'), out = path.join(root, 'templates', 'samples'), { decode, encode } = await codecs(), RENDER = 900, THUMB = 360;
/** Original drawings from the detective kit, and CC0 pictures from The Met. crop = share of the short side around a centre. */
const SUBJECTS = {
  flat: ['filters/templates/samples/sources/holmes-silhouette.png', 'Silhouette from the detective kit', 'assets/detective_kit/elements/holmes-silhouette.svg'],
  illustration: ['filters/templates/samples/sources/typewriter.png', 'Typewriter from the detective kit', 'assets/detective_kit/elements/typewriter.svg'],
  photo: ['assets/greek/08_roman_greece/sculpture/met_248475_Marble_head_of_Epikouros.jpg', 'Marble head of Epikouros, Roman copy, The Met (CC0)', 'https://www.metmuseum.org/art/collection/search/248475'],
  scene: ['assets/art/old-masters/met_437881_Young_Woman_with_a_Water_Pitcher.jpg', 'Johannes Vermeer, Young Woman with a Water Pitcher, The Met (CC0)', 'https://www.metmuseum.org/art/collection/search/437881', { x: 0.47, y: 0.47, side: 0.86 }],
};
const FAMILY = ['filters/templates/samples/sources/chess-knight.png', 'Chess knight from the detective kit', 'assets/detective_kit/elements/chess-knight.svg'], SET = 8;
const load = ([file, , , c]) => { const i = limitSize(decode(path.join(repo, file)), 1600); if (!c) return i; const s = Math.min(i.width, i.height) * c.side; return crop(i, { x: i.width * c.x - s / 2, y: i.height * c.y - s / 2, width: s, height: s }); };
const write = (name, img) => fs.writeFileSync(path.join(out, `${name}.jpg`), encode(scale(img, THUMB, THUMB), 'jpg', 84));

const job = process.argv[2];
if (job === 'axes') { const sub = analyzeSubject(load(FAMILY)); for (const set of Object.values(axes)) for (const id of Object.keys(set)) write(id, renderTemplate(sub, id, { width: RENDER, height: RENDER, allowOffPalette: true }).image); process.exit(0); }
if (job) { let k = 0; const list = []; for (const r of renderSet(load(SUBJECTS[job]), { count: SET, width: RENDER, height: RENDER })) if (!r.rejected) { write(`set-${job}-${++k}`, r.image); list.push({ id: r.id, look: describeRecipe(r.recipe), type: r.subject.type, difference: r.distance }); } console.log(JSON.stringify(list)); process.exit(0); }

const run = (name) => new Promise((done, no) => { let s = ''; const p = spawn(process.execPath, [self, name], { stdio: ['ignore', 'pipe', 'inherit'] }); p.stdout.on('data', (d) => { s += d; }); p.on('close', (c) => (c ? no(new Error(name)) : done(s))); });
const jobs = ['axes', ...Object.keys(SUBJECTS)], res = {}; let next = 0; await Promise.all([0, 1, 2].map(async () => { while (next < jobs.length) { const j = jobs[next++]; res[j] = await run(j); } }));
const grid = (cells, cols = 4) => { const rows = []; for (let i = 0; i < cells.length; i += cols) { const r = cells.slice(i, i + cols); while (r.length < cols) r.push(['', '']); rows.push(`| ${r.map((c) => c[0]).join(' | ')} |`, `| ${r.map((c) => c[1]).join(' | ')} |`); if (!i) rows.splice(1, 0, `|${' :---: |'.repeat(cols)}`); } return rows.join('\n'); };
const pic = (n, alt) => `<img src="templates/samples/${n}.jpg" width="200" alt="${alt}">`, TITLE = { geometry: 'Geometry: what is drawn around the subject', composition: 'Composition: angle, placing, size and slices', texture: 'Texture: how the ink sits on the paper', palette: 'Palette: which site colour does which job' };
let md = `# Constructivist templates: gallery\n\nEvery picture on this page comes from \`node filters/cli/template-gallery.mjs\`. How to use the templates: [TEMPLATES.md](TEMPLATES.md).\n\n## Sets for four kinds of subject\n\nEach set is \`planSet({ count: ${SET}, seed: 1 })\` with no hand-picking. Recipes that failed a check were replaced by the next one.\n`;
for (const [t, s] of Object.entries(SUBJECTS)) { const list = JSON.parse(res[t]); md += `\n### ${subjectTypes[t].label}\n\nSource: [${s[1]}](${s[2].startsWith('http') ? s[2] : `../${s[2]}`})\n\n${grid(list.map((r, i) => [pic(`set-${t}-${i + 1}`, r.look), `\`${r.id.replace(/-s\d+$/, '')}\`<br>${r.look}`]))}\n`; if (list.some((r) => r.type !== t)) throw new Error(`${t} was read as ${list[0].type}`); if (list.length !== SET) throw new Error(`${t}: ${list.length} of ${SET}`); }
md += `\n## The four families\n\nOne axis changes, the other three keep the baseline (\`g01-c01-t01-p01\`). Source: [${FAMILY[1]}](../${FAMILY[2]})\n`;
for (const [a, set] of Object.entries(axes)) { const cell = ([id, v]) => [pic(id, v.label), `\`${id}\` **${v.name}**<br>${v.label}`]; md += `\n### ${TITLE[a]}\n\n${grid(Object.entries(set).filter(([, v]) => !v.offPalette).map(cell))}\n`; const x = Object.entries(set).filter(([, v]) => v.offPalette); if (x.length) md += `\nOutside the four site colours. These are refused unless \`allowOffPalette\` is set:\n\n${grid(x.map(cell), 3)}\n`; }
fs.writeFileSync(path.join(root, 'TEMPLATES-GALLERY.md'), md); console.log('TEMPLATES-GALLERY.md written');
