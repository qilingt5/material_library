// Registry and convenience helpers for all filters.
import * as blackWhite from './blackWhite.js';
import * as sketch from './sketch.js';
import * as cyberpunk from './cyberpunk.js';
import * as parchment from './parchment.js';
import * as halftone from './halftone.js';
import * as sepia from './sepia.js';
import * as duotone from './duotone.js';
import * as pixelate from './pixelate.js';
import * as posterize from './posterize.js';
import * as vignette from './vignette.js';
import * as comic from './comic.js';
import * as glitch from './glitch.js';
import * as oilpaint from './oilpaint.js';
import * as watercolor from './watercolor.js';
import * as engraving from './engraving.js';
import * as mosaic from './mosaic.js';
import * as stainedglass from './stainedglass.js';
import * as lowpoly from './lowpoly.js';
import * as blueprint from './blueprint.js';
import * as vasepainting from './vasepainting.js';
import * as material from './material.js';
import * as sharpen from './sharpen.js';
import * as denoise from './denoise.js';
import * as adjust from './adjust.js';
import * as finish from './finish.js';
import * as colorMatch from './colorMatch.js';
import * as recolor from './palette.js';
import * as cutout from './cutout.js';
import * as movements from './movements/index.js';
import { catalog } from './catalog.js';
import { drawText } from './text/render.js';
import { createImage } from './utils.js';
import { flatten } from './artkit.js';

export const filters = { blackWhite, sketch, cyberpunk, parchment, halftone, sepia, duotone, pixelate, posterize, vignette, comic, glitch,
  oilpaint, watercolor, engraving, mosaic, stainedglass, lowpoly, blueprint, vasepainting, material, sharpen, denoise, adjust, finish, colorMatch, recolor, cutout, ...movements };

/**
 * [{ name, description, defaults, group, movement, period, year }, ...]
 * Pass a group id (see `groups` in catalog.js) to list only that part of the catalog, or { sort: 'year' } for chronological order.
 */
export function listFilters({ group = null, sort = null } = {}) {
  const list = Object.values(filters).map(({ name, description, defaults }) => ({ name, description, defaults, ...catalog[name] })).filter((f) => !group || f.group === group);
  return sort === 'year' ? list.sort((a, b) => (a.year ?? Infinity) - (b.year ?? Infinity)) : list;
}

/**
 * Apply one filter to an image ({width,height,data:RGBA}) and return a new image.
 * name may also be an array of names / {name, options} steps to chain filters; a { text, options } step
 * letters that string onto the picture (see text/; load its fonts first).
 */
export function applyFilter(name, img, options = {}) {
  if (Array.isArray(name)) {
    return name.reduce((cur, step) => {
      const s = typeof step === 'string' ? { name: step } : step;
      if (s.text !== undefined) return drawText(cur, s.text, s.options);
      return applyFilter(s.name, cur, s.options);
    }, img);
  }
  const f = filters[name];
  if (!f) throw new Error(`Unknown filter "${name}". Available: ${Object.keys(filters).join(', ')}`);
  return f.apply(img, options);
}

/**
 * Runs a filter on a transparent layer (a renderText result, a cut-out) and keeps its shape: the colours are
 * filtered and the original transparency is put back.
 */
export function filterLayer(layer, name, options = {}) {
  const { width, height, data } = layer, mean = [0, 0, 0];
  let weight = 0;
  for (let j = 0; j < data.length; j += 4) { const a = data[j + 3]; weight += a; for (let c = 0; c < 3; c++) mean[c] += data[j + c] * a; }
  // see-through areas take the layer's own average colour, so edges do not pick up a foreign halo
  const colored = applyFilter(name, flatten(layer, weight ? mean.map((v) => v / weight) : [255, 255, 255]), options), out = createImage(width, height);
  if (colored.width !== width || colored.height !== height) throw new Error(`"${name}" changes the picture size, so it cannot filter a layer`);
  out.data.set(colored.data);
  for (let j = 3; j < data.length; j += 4) out.data[j] = data[j];
  return out;
}

/**
 * Generator for animation: yields one filtered image per frame, passing `frame` (and any per-frame
 * options from `perFrame(frame)`) to the filter. Works with any filter; glitch is the one that uses `frame`.
 *   for (const img of frames('glitch', src, { seed: 7, burstChance: 0.5 }, 60)) draw(img);
 */
export function* frames(name, img, options = {}, count = 30, { start = 0, perFrame = null } = {}) {
  for (let f = start; f < start + count; f++) {
    yield applyFilter(name, img, { ...options, frame: f, ...(perFrame ? perFrame(f) : {}) });
  }
}

// ---- Browser helpers (use canvas; not needed in Node) ----

/** Reads an <img>, <canvas>, ImageBitmap or URL string into {width,height,data}. maxSide downsizes large photos. */
export async function loadImageData(source, maxSide = 0) {
  let el = source;
  if (typeof source === 'string') {
    el = new Image();
    el.crossOrigin = 'anonymous';
    el.src = source;
    await el.decode();
  }
  let w = el.naturalWidth || el.width, h = el.naturalHeight || el.height;
  if (maxSide && Math.max(w, h) > maxSide) { const k = maxSide / Math.max(w, h); w = Math.round(w * k); h = Math.round(h * k); }
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(el, 0, 0, w, h);
  return ctx.getImageData(0, 0, w, h);
}

/** Draws an {width,height,data} image onto a canvas (resizing the canvas). */
export function drawToCanvas(canvas, img) {
  canvas.width = img.width; canvas.height = img.height;
  const data = img instanceof ImageData ? img : new ImageData(new Uint8ClampedArray(img.data), img.width, img.height);
  canvas.getContext('2d').putImageData(data, 0, 0);
  return canvas;
}

/** Convenience: filter a canvas in place. */
export function applyToCanvas(canvas, name, options = {}) {
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const out = applyFilter(name, ctx.getImageData(0, 0, canvas.width, canvas.height), options);
  return drawToCanvas(canvas, out);
}

export { catalog, groups } from './catalog.js';
export { renderText, drawText, prepareFonts, loadFont, loadBundledFont, bundledFonts, styles as textStyles, listStyles } from './text/index.js';
export { presets, listPresets, applyPreset, presetSteps, recommend } from './presets.js';

export default filters;
