#!/usr/bin/env node
// Artistic lettering from the command line: a UTF-8 string in, a PNG or JPEG out.
//
//   node filters/cli/text.mjs "Midsummer Night" --style neon --out out/neon.png
//   node filters/cli/text.mjs "春眠不覺曉" --style ink --out out/ink.png
//   node filters/cli/text.mjs "HELLO" --style gold --on photo.jpg --position bottom --filter seaGlass --out out/card.jpg
//   node filters/cli/text.mjs --text-file poem.txt --font my-font.otf --out out/poem.png
import fs from 'node:fs';
import path from 'node:path';
import { renderText, drawText, listStyles, bundledFonts, textShapes } from '../text/index.js';
import { applyFilter, filterLayer } from '../index.js';
import { limitSize } from '../layout.js';
import { parseArgs, codecs, fontsFor } from './common.mjs';

const { flags, inputs } = parseArgs(process.argv.slice(2));

if (flags['list-styles']) {
  for (const s of listStyles()) console.log(`${s.name.padEnd(13)} ${s.description}  [font: ${s.font}]`);
  process.exit(0);
}
if (flags['list-fonts']) {
  for (const [id, f] of Object.entries(bundledFonts)) console.log(`${id.padEnd(17)} ${f.about}`);
  process.exit(0);
}
if (flags.help || flags.h || (!inputs.length && !flags['text-file'])) {
  console.log(`Usage: text.mjs "your text" [options]      (write \\n for a new line)
  --text-file <file>   read the text (UTF-8) from a file instead; - for standard input
  --style <name>       artistic style (--list-styles)
  --font <id|file>     bundled font (--list-fonts) or your own .ttf/.otf/.ttc; commas give fallbacks
  --color <#rrggbb>    main colour;  --colors a,b,c  replace the style's colours in order
  --size <px>          type size (default 144, or fitted when --width/--height or --on are given)
  --width N --height N canvas size      --background <#rrggbb|image|transparent>
  --align left|center|right   --line-align start|center|end   --vertical | --horizontal
  --letter-spacing <em>   --line-height <x>
  --curve <degrees>    --wave <0..1>   --jitter <0..1>   --seed N
  --picture <image>    picture seen through the letters (style "window")
  --shape <s>          fill a circle, diamond, triangle, or the opaque part of a transparent PNG
  --on <image>         letter onto a picture;  --position center|top|bottom|left|right|top-left|...
  --mode <blend>       --opacity <0..1>   --max <px> (limit the picture's long side, default 1600)
  --filter <name>      image filter for the --on picture (before lettering)
  --filter-text <name> image filter for the lettering only (keeps its transparency)
  --filter-all <name>  image filter for the finished result
  --out <file>         output .png or .jpg (default out/text.png)   --quality N`);
  process.exit(flags.help || flags.h ? 0 : 1);
}

try {
  const words = flags['text-file'] ? fs.readFileSync(flags['text-file'] === '-' ? 0 : flags['text-file']) : inputs.join(' ').replace(/\\n/g, '\n');
  const text = typeof words === 'string' ? words : new TextDecoder('utf-8', { fatal: true }).decode(words).replace(/\n$/, '');
  const { decode, encode } = await codecs(), style = flags.style || 'plain', maxSide = +(flags.max || 1600);
  const picture = (file) => limitSize(decode(file), maxSide);
  const num = (k) => (flags[k] === undefined ? undefined : +flags[k]);
  const options = { style, font: await fontsFor(text, style, flags.font), seed: num('seed') ?? 1, curve: num('curve') ?? 0, wave: num('wave') ?? 0, jitter: num('jitter') ?? 0, letterSpacing: num('letter-spacing') ?? 0 };
  if (flags.color) options.color = flags.color;
  if (flags.colors) options.colors = String(flags.colors).split(',');
  for (const [flag, key] of [['size', 'size'], ['width', 'width'], ['height', 'height'], ['line-height', 'lineHeight']]) if (num(flag)) options[key] = num(flag);
  if (flags.align) options.align = flags.align;
  if (flags['line-align']) options.lineAlign = flags['line-align'];
  if (flags.vertical) options.writing = 'vertical';
  if (flags.horizontal) options.writing = 'horizontal';
  if (flags.picture) options.picture = picture(flags.picture);
  if (flags.shape) options.shape = textShapes.includes(flags.shape) ? flags.shape : picture(flags.shape);
  if (flags.background) options.background = flags.background === 'transparent' ? 'transparent' : /^#?[0-9a-f]{6}$/i.test(flags.background) ? flags.background : picture(flags.background);

  let out;
  if (flags.on) {
    let base = picture(flags.on);
    if (flags.filter) base = applyFilter(flags.filter, base);
    const place = { position: flags.position || 'center', mode: flags.mode || 'normal', opacity: num('opacity') ?? 1 };
    if (flags['filter-text']) {
      // draw onto a clear sheet first, filter that, then set it on the picture
      const sheet = drawText({ width: base.width, height: base.height, data: new Uint8ClampedArray(base.data.length) }, text, { ...options, ...place, mode: 'normal', opacity: 1 });
      const { blend } = await import('../compose.js');
      out = blend(base, filterLayer(sheet, flags['filter-text']), { mode: place.mode, opacity: place.opacity });
      out.info = sheet.info;
    } else out = drawText(base, text, { ...options, ...place });
  } else {
    out = renderText(text, { ...options, size: options.size ?? (options.width || options.height || options.shape ? 0 : 144) });
    if (flags['filter-text']) out = Object.assign(filterLayer(out, flags['filter-text']), { info: out.info });
  }
  const info = out.info;
  if (flags['filter-all']) out = applyFilter(flags['filter-all'], out);

  const file = path.resolve(flags.out || 'out/text.png'), format = /\.jpe?g$/i.test(file) ? 'jpg' : 'png';
  if (format === 'jpg' && out.data.some((v, i) => i % 4 === 3 && v < 255)) out = (await import('../compose.js')).fillBackground(out, '#ffffff');
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, encode(out, format, +(flags.quality || 92)));
  if (info?.missing.length) console.warn(`No loaded font has: ${info.missing.join(' ')} (drawn as boxes)`);
  console.log(`${file}  ${out.width}x${out.height}, type ${Math.round(info.size)} px, ${info.lines} line(s)`);
} catch (e) {
  console.error(e.message);
  process.exit(1);
}
