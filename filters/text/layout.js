// Turns a UTF-8 string into positioned glyphs: font fallback, kerning, ligatures, line wrapping (Pretext decides
// where each language allows a break, see breaking.js) and vertical (top to bottom, right to left) writing.
// Coordinates are pixels, y down; a glyph's (x, y) is its origin on the baseline and `rotate` turns it about that point.

import { breakParagraph, flowParagraph } from './breaking.js';

// Scripts that need reordering or contextual joining. Drawing them letter by letter would give wrong text, so refuse.
const UNSUPPORTED = /[\p{Script=Arabic}\p{Script=Hebrew}\p{Script=Syriac}\p{Script=Thaana}\p{Script=Nko}\p{Script=Devanagari}\p{Script=Bengali}\p{Script=Gurmukhi}\p{Script=Gujarati}\p{Script=Oriya}\p{Script=Tamil}\p{Script=Telugu}\p{Script=Kannada}\p{Script=Malayalam}\p{Script=Sinhala}\p{Script=Thai}\p{Script=Lao}\p{Script=Tibetan}\p{Script=Myanmar}\p{Script=Khmer}]/u;
const CJK = /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Bopomofo}\u3000-\u303f\uff00-\uff60\ufe10-\ufe4f]/u;
const UPRIGHT = /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Bopomofo}\p{Script=Hangul}\u3000-\u303f\uff00-\uff60\ufe10-\ufe4f\u2014\u2025\u2026\u2018\u2019\u201c\u201d]/u;
/** Marks that lie along the line, so in a column they turn with it when the font has no vertical form. */
const TURNS = /[\u3008-\u3011\u3014-\u301c\u30fc\uff08\uff09\uff0d\uff3b\uff3d\uff5b-\uff5e\u2014\u2025\u2026]/u;
const IGNORABLE = /^[\u00ad\u200c\u200d\u2060\ufe00-\ufe0f\ufeff\u{e0100}-\u{e01ef}]$/u;

/** A string or UTF-8 bytes -> clean text (normalised, with only "\n" as a control character). */
export function cleanText(input) {
  let s;
  if (typeof input === 'string') s = input;
  else if (ArrayBuffer.isView(input) || input instanceof ArrayBuffer) {
    try { s = new TextDecoder('utf-8', { fatal: true }).decode(input); } catch { throw new Error('The text is not valid UTF-8'); }
  } else throw new Error('Text must be a string or UTF-8 bytes');
  if (/\p{Surrogate}/u.test(s)) throw new Error('The text has an unpaired surrogate, so it is not valid Unicode');
  s = s.replace(/^\ufeff/, '').replace(/\r\n?|\u2028|\u2029/g, '\n').replace(/\t/g, '    ').replace(/(?!\n)\p{Cc}/gu, '').normalize('NFC');
  const bad = s.match(UNSUPPORTED);
  if (bad) throw new Error(`"${bad[0]}" belongs to a script that needs a shaping engine (right-to-left, Indic or South-East Asian), which this renderer does not have`);
  return s;
}

export const isCJK = (s) => CJK.test(s);

const clusters = (s) => (typeof Intl !== 'undefined' && Intl.Segmenter ? Array.from(new Intl.Segmenter().segment(s), (x) => x.segment) : Array.from(s.match(/\P{M}\p{M}*|\p{M}+/gu) || []));

/** Glyphs for one line: each with its advance (letter spacing included). */
function shape(paragraph, o) {
  const { fonts, size, spacing, vertical, features, missing } = o;
  const chars = [];
  for (const cluster of clusters(paragraph)) {
    const cps = Array.from(cluster).filter((c) => !IGNORABLE.test(c) && c !== '\u200b');
    if (!cps.length) { if (cluster.includes('\u200b')) chars.push({ c: '\u200b', font: null, cluster }); continue; }
    const code = cps.map((c) => c.codePointAt(0));
    const font = fonts.find((f) => code.every((p) => f.has(p))) || fonts.find((f) => f.has(code[0])) || null;
    cps.forEach((c) => chars.push({ c, font: c === ' ' || c === '\u3000' ? font || fonts[0] : font, cluster }));
  }
  const out = [];
  for (let i = 0; i < chars.length;) {
    const { font } = chars[i];
    let j = i + 1;
    while (j < chars.length && chars[j].font === font) j++;
    const run = chars.slice(i, j);
    i = j;
    if (!font) {
      // a zero-width break, or characters that no font has
      for (const { c } of run) {
        if (c === '\u200b') { out.push({ c, gid: 0, font: null, adv: 0, blank: true }); continue; }
        missing.add(c);
        out.push({ c, gid: 0, font: null, adv: (CJK.test(c) || c.codePointAt(0) > 0x2000 ? 1 : 0.6) * size + spacing, missing: true });
      }
      continue;
    }
    const k = size / font.unitsPerEm, plain = run.map(({ c }) => font.glyphFor(c.codePointAt(0)));
    const shaped = font.substitute(plain, features);
    shaped.forEach((g, n) => {
      const c = run[g.at].c, blank = c === ' ' || c === '\u3000';
      const upright = vertical && (UPRIGHT.test(c));
      const turned = upright && g.gid === plain[g.at] && TURNS.test(c);
      const sideways = vertical && !upright;
      let adv = upright ? size : font.advance(g.gid) * k;
      if (!vertical || sideways) { const next = shaped[n + 1]; if (next) adv += font.kern(g.gid, next.gid) * k; }
      out.push({ c, gid: g.gid, font, adv: adv + spacing, blank, upright, turned, sideways });
    });
  }
  return out;
}

const measure = (line, spacing) => { let n = line.length; while (n && line[n - 1].blank) n--; let w = 0; for (let i = 0; i < n; i++) w += line[i].adv; return n ? w - spacing : 0; };

/**
 * layout(text, { fonts, size, maxLength, align, letterSpacing, lineHeight, writing, ligatures, features, balance, spans })
 *   fonts          fallback chain of parsed fonts, first choice first
 *   maxLength      wrap at this line width (column height in vertical writing); 0 = only at "\n"
 *   align          'start' | 'center' | 'end'
 *   letterSpacing  in em; lineHeight as a multiple of size
 *   balance        even out wrapped lines (default true)
 *   spans          for shaped text (horizontal): (line) => { x, width } of that line, or null after the last one;
 *                  maxLength is then the width of the whole shape
 * Returns { glyphs, width, height, lines, overflow, split, missing } for the text block with its corner at 0,0.
 */
export function layout(input, { fonts, size = 96, maxLength = 0, align = 'start', letterSpacing = 0, lineHeight = 1.25, writing = 'horizontal', ligatures = true, features = [], balance = true, spans = null } = {}) {
  if (!fonts?.length) throw new Error('layout needs at least one font');
  const text = cleanText(input), vertical = writing === 'vertical', spacing = letterSpacing * size, missing = new Set();
  const tags = ['ccmp', ...(ligatures && !letterSpacing ? ['liga', 'clig', 'calt'] : []), ...(vertical ? ['vert', 'vrt2'] : []), ...features];
  const o = { fonts, size, spacing, vertical, features: tags, missing };
  // the width of any piece of text, as it will be drawn (measuring does not count as using a character)
  const widthOf = (piece) => shape(piece, { ...o, missing: new Set() }).reduce((w, g) => w + g.adv, 0);
  let split = false, rest = false, texts;
  if (spans) {
    const flow = flowParagraph(text.replace(/\n+/g, ' '), widthOf, (n) => { const span = spans(n); return span ? (span.width > size ? span.width + spacing : 0) : null; });
    texts = flow.lines; ({ split, rest } = flow);
  } else texts = text.split('\n').flatMap((p) => {
    if (!p || !maxLength) return [p];
    const broken = breakParagraph(p, widthOf, maxLength + spacing, balance);
    split ||= broken.split;
    return broken.lines;
  });
  const lines = texts.map((t) => shape(t, o));
  const lengths = lines.map((l) => measure(l, spacing)), longest = Math.max(0, ...lengths), length = maxLength ? Math.max(maxLength, spans ? 0 : longest) : longest;
  const step = size * lineHeight, across = step * lines.length, shift = align === 'center' ? 0.5 : align === 'end' ? 1 : 0;
  const main = fonts[0], mk = size / main.unitsPerEm, baseline = (step - (main.ascender - main.descender) * mk) / 2 + main.ascender * mk;
  const glyphs = [];
  lines.forEach((line, n) => {
    const span = spans ? spans(n) : null;
    let pen = span ? span.x + (span.width - lengths[n]) * shift : (length - lengths[n]) * shift;
    for (const g of line) {
      const k = g.font ? size / g.font.unitsPerEm : 0;
      if (!g.blank) {
        const item = { c: g.c, font: g.font, gid: g.gid, size, line: n, rotate: 0, missing: !!g.missing, advance: g.adv - spacing };
        if (!vertical) Object.assign(item, { x: pen, y: n * step + baseline });
        else {
          const centre = across - (n + 0.5) * step;
          if (g.missing) Object.assign(item, { x: centre - item.advance / 2, y: pen + 0.88 * size });
          else if (g.turned) Object.assign(item, { x: centre - 0.38 * size, y: pen + size / 2 - (g.font.advance(g.gid) * k) / 2, rotate: Math.PI / 2 });
          else if (g.upright) Object.assign(item, { x: centre - (g.font.advance(g.gid) * k) / 2, y: pen + 0.88 * size });
          else Object.assign(item, { x: centre - (g.font.capHeight * k) / 2, y: pen, rotate: Math.PI / 2 });
        }
        glyphs.push(item);
      }
      pen += g.adv;
    }
  });
  return { glyphs, width: vertical ? across : length, height: vertical ? length : across, lines: lines.length, overflow: rest || (!spans && maxLength ? longest > maxLength + 0.5 : false), split, missing: [...missing] };
}
