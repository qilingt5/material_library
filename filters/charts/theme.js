// Colours, sizes and scales shared by every chart.
import { parseColor, rampColor } from '../utils.js';

export const hex = (c) => '#' + c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
const ramp = (...c) => c.map((h, i) => [i / (c.length - 1), parseColor(h)]);
/** Mixes two colours; t = 0 gives a. Used for tints on the chart surface. */
export const blendHex = (a, b, t) => { const p = parseColor(a), q = parseColor(b); return hex(p.map((v, i) => v + (q[i] - v) * t)); };
export const lum = (h) => { const [r, g, b] = parseColor(h).map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
/** Near-black or white, whichever reads better on a fill. */
export const inkOn = (fill) => (lum(fill) > 0.3 ? '#191919' : '#ffffff');

/** One-direction scales run light to dark (viridis and magma: dark to light). Diverging scales have a neutral middle. */
export const SCALES = {
  blues: ramp('#eef5fd', '#cce3fd', '#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0e3d7e'),
  oranges: ramp('#fff3ea', '#fedcc4', '#fdb98d', '#f99358', '#f47230', '#cf561b', '#a33f10', '#742a08'),
  purples: ramp('#f5f3fd', '#ddd7f9', '#bdb2f2', '#9887ef', '#7a5fe8', '#6a4ce2', '#4d34b0', '#33207c'),
  greens: ramp('#eef8f1', '#cdebd6', '#9fd8b0', '#63c081', '#2aa556', '#008a3c', '#006c2f', '#004d22'),
  greys: ramp('#f6f6f6', '#dcdcdc', '#b4b4b4', '#8a8a8a', '#626262', '#3d3d3d', '#191919'),
  viridis: ramp('#440154', '#482878', '#3e4989', '#31688e', '#26828e', '#1f9e89', '#35b779', '#6ece58', '#b5de2b', '#fde725'),
  magma: ramp('#000004', '#180f3d', '#440f76', '#721f81', '#9e2f7f', '#cd4071', '#f1605d', '#fd9668', '#feca8d', '#fcfdbf'),
  'blue-red': ramp('#1757ac', '#338ced', '#9dc8f7', '#efefef', '#f6b0ab', '#ec4647', '#a82025'),
  'blue-orange': ramp('#1757ac', '#338ced', '#9dc8f7', '#efefef', '#fdb98d', '#f47230', '#a33f10'),
};
export const DIVERGING = new Set(['blue-red', 'blue-orange']);
/** Colour of t (0..1) on a named scale or on your own array of hex colours. */
export function colorAt(scale, t) {
  const s = Array.isArray(scale) ? ramp(...scale) : SCALES[scale];
  if (!s) throw new Error(`Unknown colour scale "${scale}". Use one of: ${Object.keys(SCALES).join(', ')}`);
  return hex(rampColor(s, Math.max(0, Math.min(1, t))));
}
/** n evenly spaced steps for ordered groups, avoiding the extremes that vanish on the surface. */
export const ordered = (scale, n, lo = scale === 'viridis' || scale === 'magma' ? 0.04 : 0.34, hi = scale === 'viridis' ? 0.9 : scale === 'magma' ? 0.84 : 0.98) => Array.from({ length: n }, (_, i) => colorAt(scale, n === 1 ? (lo + hi) / 2 : lo + ((hi - lo) * i) / (n - 1)));

const light = { name: 'light', bg: '#ffffff', ink: '#191919', ink2: '#5c5c5c', axis: '#4a4a4a', grid: '#ebebeb', band: '#f4f4f4', muted: '#b9bcc2', cat: ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647'] };
export const THEMES = {
  light,
  dark: { name: 'dark', bg: '#191919', ink: '#efefef', ink2: '#a6a6a6', axis: '#8a8a8a', grid: '#2e2e2e', band: '#222222', muted: '#62656b', cat: ['#338ced', '#e76624', '#00a888', '#d28e05', '#e24d8b', '#0aac23', '#9887ef', '#eb6263'] },
  grey: { ...light, name: 'grey', cat: ['#191919', '#8a8a8a', '#4a4a4a', '#b4b4b4', '#626262', '#9e9e9e', '#333333', '#777777'] },
};
/** Output sizes: drawing units, printed width in mm and base text size. Text prints at about 7 pt in both journal sizes. */
export const SIZES = { single: { width: 360, height: 290, mm: 89, font: 10 }, double: { width: 740, height: 440, mm: 183, font: 10.5 }, slide: { width: 960, height: 540, mm: 254, font: 15 } };

export function makeTheme(name = 'light', { font = 10.5, palette } = {}) {
  const t = typeof name === 'object' ? { ...light, ...name } : THEMES[name];
  if (!t) throw new Error(`Unknown theme "${name}". Use one of: ${Object.keys(THEMES).join(', ')}`);
  return { ...t, cat: palette || t.cat, font, small: font * 0.9, title: font * 1.28, lw: Math.max(1.5, font * 0.17), dot: font * 0.33, tick: font * 0.38 };
}
export const SHAPES = ['circle', 'triangle', 'square', 'diamond', 'down', 'cross', 'plus', 'star'];
