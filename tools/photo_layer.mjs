// Lay overlays from assets/photo_kit over a photograph, with the library's own blend().
// usage: node tools/photo_layer.mjs PHOTO OUT.jpg OVERLAY[:strength] [OVERLAY[:strength] ...]     e.g. leak-amber:0.7 grain-fine
// OVERLAY is a name from kit.json (overlays or shadows) or a path. The overlay is cropped to the shape of the photo.
import fs from 'node:fs';
import path from 'node:path';
import { codecs, repo } from '../filters/cli/common.mjs';
import { blend } from '../filters/compose.js';
import { scale, crop } from '../filters/layout.js';

const [photo, out, ...layers] = process.argv.slice(2);
if (!photo || !out || !layers.length) { console.error('usage: node tools/photo_layer.mjs PHOTO OUT.jpg OVERLAY[:strength] ...'); process.exit(1); }
const kitDir = path.join(repo, 'assets', 'photo_kit'), kit = JSON.parse(fs.readFileSync(path.join(kitDir, 'kit.json'), 'utf8')), all = [...kit.overlays, ...kit.shadows];
const { decode, encode } = await codecs();
let img = decode(photo);
for (const l of layers) {
  const [name, s] = l.split(/:(?=[\d.]+$)/), k = all.find((o) => path.basename(o.file, '.jpg') === name) || (fs.existsSync(name) ? { file: path.resolve(name), blend: 'screen', strength: 1 } : null);
  if (!k) { console.error(`Unknown overlay "${name}". Use one of: ${all.map((o) => path.basename(o.file, '.jpg')).join(', ')}`); process.exit(1); }
  const o = decode(path.resolve(kitDir, k.file)), f = Math.min(o.width / img.width, o.height / img.height), w = Math.round(img.width * f), h = Math.round(img.height * f);
  const fit = scale(crop(o, { x: (o.width - w) >> 1, y: (o.height - h) >> 1, width: w, height: h }), img.width, img.height);
  img = blend(img, fit, { mode: k.blend, opacity: s === undefined ? k.strength : +s });
}
fs.writeFileSync(out, encode(img, 'jpg', 90)); console.log(out);
