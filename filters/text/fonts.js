// The bundled open-licensed typefaces, and loading of your own. Loading is asynchronous (file or network);
// rendering is not, so load what you need first and then render as often as you like.
import { parseFont } from './font.js';

/** id -> { file (under filters/fonts/), about }. All are SIL Open Font License 1.1; see the licence beside each file. */
export const bundledFonts = {
  'playfair-black': { file: 'playfair-display/PlayfairDisplay-Black.ttf', about: 'high-contrast editorial serif, black' },
  'playfair-bold': { file: 'playfair-display/PlayfairDisplay-Bold.ttf', about: 'high-contrast editorial serif, bold' },
  'playfair-italic': { file: 'playfair-display/PlayfairDisplay-BoldItalic.ttf', about: 'editorial serif italic' },
  abril: { file: 'abril-fatface/AbrilFatface-Regular.ttf', about: 'heavy nineteenth-century poster serif' },
  bebas: { file: 'bebas-neue/BebasNeue-Regular.ttf', about: 'tall condensed capitals' },
  cinzel: { file: 'cinzel/Cinzel-Regular.ttf', about: 'Roman inscriptional capitals' },
  'cinzel-black': { file: 'cinzel/Cinzel-Black.ttf', about: 'Roman inscriptional capitals, black' },
  blackletter: { file: 'unifraktur-maguntia/UnifrakturMaguntia-Regular.ttf', about: 'German blackletter' },
  pacifico: { file: 'pacifico/Pacifico-Regular.ttf', about: '1950s brush script' },
  monoton: { file: 'monoton/Monoton-Regular.ttf', about: 'multi-line neon display capitals' },
  pixel: { file: 'press-start-2p/PressStart2P-Regular.ttf', about: 'arcade pixel font' },
  'ma-shan': { file: 'ma-shan-zheng/MaShanZheng-Regular.ttf', about: 'Chinese brush calligraphy (mainly simplified characters)' },
  'yuji-boku': { file: 'yuji-boku/YujiBoku-Regular.ttf', about: 'heavy Japanese brush; kana and most traditional characters' },
  iansui: { file: 'iansui/Iansui-Regular.ttf', about: 'Chinese handwriting with full traditional coverage' },
  kuaile: { file: 'zcool-kuaile/ZCOOLKuaiLe-Regular.ttf', about: 'playful rounded Chinese display (simplified characters)' },
  'noto-tc-black': { file: 'noto-serif-tc/NotoSerifTC-Black.ttf', about: 'heavy Chinese Ming serif, traditional and simplified' },
};
/** Tried, in order, for characters the chosen font lacks. */
export const fallbackFonts = ['noto-tc-black', 'playfair-black'];

const registry = new Map();

/** Parses font bytes and, when `name` is given, makes the font available to renderText by that name. */
export function loadFont(bytes, name, options) {
  const font = parseFont(bytes, options);
  if (name) registry.set(name, font);
  return font;
}

export async function loadBundledFont(id) {
  if (registry.has(id)) return registry.get(id);
  const entry = bundledFonts[id];
  if (!entry) throw new Error(`Unknown font "${id}". Bundled fonts: ${Object.keys(bundledFonts).join(', ')}`);
  const url = new URL(`../fonts/${entry.file}`, import.meta.url);
  let bytes;
  if (url.protocol === 'file:') bytes = await (await import('node:fs/promises')).readFile(url);
  else {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`Could not load ${url.href} (${res.status})`);
    bytes = await res.arrayBuffer();
  }
  return loadFont(bytes, id);
}

/** A parsed font, a registered name, or a list of either -> list of parsed fonts. */
/** The font with this id if it has been loaded, else null. */
export const loadedFont = (id) => registry.get(id) || null;

export function resolveFonts(fonts) {
  return [fonts].flat().map((f) => {
    if (typeof f !== 'string') return f;
    const found = registry.get(f);
    if (!found) throw new Error(bundledFonts[f] ? `Font "${f}" is not loaded yet: await loadBundledFont('${f}') or prepareFonts() first` : `Unknown font "${f}". Load your own with loadFont(bytes, "${f}")`);
    return found;
  });
}
