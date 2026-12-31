#!/usr/bin/env node
// Writes text-gallery/*.jpg and TEXT-GALLERY.md: one sample of every text style and of the main layout options.
import fs from 'node:fs';
import path from 'node:path';
import { repo, codecs, fontsFor } from './common.mjs';
import { renderText, drawText, listStyles } from '../text/index.js';
import { applyFilter } from '../index.js';
import { fitCover } from '../layout.js';

const here = path.join(repo, 'filters'), dir = path.join(here, 'text-gallery');
const { decode, encode } = await codecs();
const art = (folder, start) => {
  const at = path.join(repo, 'assets', 'art', folder), file = fs.readdirSync(at).sort().find((f) => f.startsWith(start));
  if (!file) throw new Error(`No ${start}* in ${at}`);
  return decode(path.join(at, file));
};
const merced = art('american-landscape-and-realism', 'met_10150');

const W = 720, H = 420, sheet = (background) => ({ width: W, height: H, background });
const styleSamples = {
  plain: ['Stay curious', sheet('#f4f1ea')], gradient: ['Sunset Drive', sheet('#f7f2ea')], outline: ['OUTLINE', sheet('#1d2430')],
  shadow: ['Long Shadow', sheet('#f1c24a')], extrude: ['DEPTH', sheet('#20242c')], neon: ['Open Late', sheet()], gold: ['Golden Age', sheet()],
  chrome: ['CHROME', sheet('#1a0f3c')], letterpress: ['Letterpress & Co.', sheet('#efe9dc')], ink: ['寧靜致遠', sheet('#f3eee2')], seal: ['江山如畫', sheet('#efe8d8')],
  chalk: ['今日特餐\nSoup of the day', sheet()], spray: ['NO WALLS', sheet('#b9b4ac')], riso: ['PRINT CLUB', sheet('#f3efe4')], glitch: ['SIGNAL LOST', sheet()],
  pop: ['KAPOW!', sheet('#2f7fd1')], papercut: ['春節快樂', sheet('#f6ead4')], window: ['YOSEMITE', { picture: merced, ...sheet('#f4f1ea') }],
};
const prose = 'Good typography is invisible; artistic typography wants to be seen. Words become shapes, and shapes become pictures that can be read. Letters curve, stack, glow and drip; a sentence can be a mountain, a lamp or a moon.';
const layouts = [
  ['vertical', 'Vertical Chinese, right to left', '春眠不覺曉，\n處處聞啼鳥。\n夜來風雨聲，\n花落知多少。', { style: 'ink', writing: 'vertical', width: 600, height: 600, background: '#f3eee2' }],
  ['circle', 'Set inside a circle', prose, { font: 'playfair-black', shape: 'circle', width: 600, height: 600, background: '#f4f1ea' }],
  ['diamond', 'Set inside a diamond', '床前明月光，疑是地上霜。舉頭望明月，低頭思故鄉。床前明月光，疑是地上霜。舉頭望明月，低頭思故鄉。', { style: 'gradient', shape: 'diamond', width: 600, height: 600, background: '#f4f1ea' }],
  ['curve', 'Along an arc', 'AROUND THE WORLD IN EIGHTY DAYS', { font: 'cinzel-black', curve: 150, color: '#7a2e1d', width: 600, height: 600, background: '#f4f1ea' }],
  ['wave', 'Wave and jitter', 'Ride the wave', { style: 'pop', wave: 1.2, jitter: 0.5, width: 600, height: 600, background: '#2f7fd1' }],
];
// lettering over a filtered painting
const overlays = [
  ['over-neon', 'duskFlare, then neon lettering', () => drawText(applyFilter('duskFlare', fitCover(merced, 900, 600)), 'Golden Hour', { style: 'neon', position: 'top', boxWidth: 0.7 })],
  ['over-seal', 'A painting with a vertical title and a seal', () => {
    let image = fitCover(art('chinese-painting', ''), 900, 600);
    image = drawText(image, '山高水長', { style: 'ink', writing: 'vertical', position: 'top-right', boxHeight: 0.75, color: 'auto' });
    return drawText(image, '長樂未央', { style: 'seal', position: 'bottom-left', boxWidth: 0.16 });
  }],
];

fs.mkdirSync(dir, { recursive: true });
const save = (name, image) => fs.writeFileSync(path.join(dir, `${name}.jpg`), encode(image, 'jpg', 86));
const render = async (text, options) => renderText(text, { ...options, font: await fontsFor(text, options.style || 'plain', options.font) });

const rows = [];
for (const { name, description } of listStyles()) {
  const [text, options] = styleSamples[name];
  save(name, await render(text, { style: name, ...options }));
  rows.push([name, `**\`${name}\`** — ${description}`]);
}
const more = [];
for (const [name, about, text, options] of layouts) { save(name, await render(text, options)); more.push([name, about]); }
for (const [name, about, make] of overlays) {
  for (const [text, style] of [['Golden Hour', 'neon'], ['山高水長', 'ink'], ['長樂未央', 'seal']]) await fontsFor(text, style);
  save(name, make());
  more.push([name, about]);
}

const table = (list) => {
  const out = ['| | |', '|---|---|'];
  for (let i = 0; i < list.length; i += 2) {
    const pair = [list[i], list[i + 1]].map((c) => (c ? `![${c[0]}](text-gallery/${c[0]}.jpg)<br>${c[1]}` : ''));
    out.push(`| ${pair.join(' | ')} |`);
  }
  return out.join('\n');
};
fs.writeFileSync(path.join(here, 'TEXT-GALLERY.md'), `# Text renderer gallery\n\nMade by \`npm run text-gallery\`. Paintings: public-domain works from \`assets/art/\`. [How to use it](TEXT.md).\n\n## Styles\n\n${table(rows)}\n\n## Layout and pictures\n\n${table(more)}\n`);
console.log(`${rows.length + more.length} samples in ${dir}`);
