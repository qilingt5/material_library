// Line breaking, done by Pretext (vendor/pretext): it knows where each language lets a line end. It asks a canvas
// for text widths; here the widths come from our own font reader, so what is measured is exactly what is drawn.
// Pretext also follows the rules of whichever browser it finds itself in and of the page's language. Lettering is
// drawn here, not by the browser, so both are pinned: the same string breaks the same way everywhere.
import { prepareWithSegments, layoutNextLine, layoutWithLines, clearCache, setLocale } from '../vendor/pretext/layout.js';

const FONT = '16px "material-library-text"';
const RULES = { userAgent: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36', vendor: '', platform: '', language: '' };
let measure = () => 0;
setLocale(''); // no page language

class MeasuringCanvas {
  getContext() { return { font: FONT, measureText: (text) => ({ width: measure(text) }) }; }
}

/** Sets a global for the duration of one synchronous call; returns what puts the old one back. */
function swap(name, value) {
  const before = Object.getOwnPropertyDescriptor(globalThis, name);
  Object.defineProperty(globalThis, name, { value, configurable: true, writable: true });
  return () => { if (before) Object.defineProperty(globalThis, name, before); else delete globalThis[name]; };
}

/** Runs fn with Pretext measuring through `widthOf` under the pinned rules, then restores the page's globals. */
function measuringWith(widthOf, fn) {
  const restore = [swap('OffscreenCanvas', MeasuringCanvas), swap('navigator', RULES)];
  measure = widthOf;
  try { clearCache(); return fn(); } finally {
    clearCache();
    restore.forEach((put) => put());
  }
}

/** Evens out the lines: same number of them, breaking where the squared unused space is smallest. */
function balance(prepared, lines, max) {
  const { segments, widths, kinds } = prepared, count = lines.length;
  if (count < 2 || count > 12 || segments.length > 400 || kinds.includes('soft-hyphen')) return lines;
  const space = (i) => kinds[i] === 'preserved-space' || kinds[i] === 'space', sum = [0];
  for (let i = 0; i < segments.length; i++) sum.push(sum[i] + widths[i]);
  const width = (a, b) => { let n = b; while (n > a && space(n - 1)) n--; return sum[n] - sum[a]; };
  let cost = sum.map((_, i) => (i ? Infinity : 0));
  const from = [];
  for (let k = 0; k < count; k++) {
    const next = sum.map(() => Infinity), back = [];
    // later starts are tried first, so a tie leaves the longer lines at the top
    for (let j = 1; j < sum.length; j++) for (let i = j - 1; i >= 0; i--) {
      const w = width(i, j);
      if (w > max + 0.01) break;
      const c = cost[i] + (max - w) ** 2;
      if (c < next[j] - 0.01) { next[j] = c; back[j] = i; }
    }
    cost = next; from.push(back);
  }
  if (!Number.isFinite(cost[segments.length])) return lines;
  const out = [];
  for (let k = count - 1, j = segments.length; k >= 0; k--) { const i = from[k][j]; out.unshift(segments.slice(i, j).join('')); j = i; }
  return out;
}

/**
 * Breaks one paragraph into lines of at most `max` wide. -> { lines: [string], split } where `split` says a
 * word had to be cut because it is longer than a line.
 */
export function breakParagraph(paragraph, widthOf, max, even = true) {
  return measuringWith(widthOf, () => {
    const prepared = prepareWithSegments(paragraph, FONT, { whiteSpace: 'pre-wrap' }), { lines } = layoutWithLines(prepared, max, 1);
    const split = lines.some((l) => l.end.graphemeIndex > 0), text = lines.map((l) => l.text);
    return { lines: even && !split ? balance(prepared, text, max) : text, split };
  });
}

/**
 * Flows one paragraph through lines of differing widths: widthFor(line) is called for line 0, 1, 2 ... and gives
 * that line's width, 0 to leave it empty, or null when there are no more lines.
 * -> { lines: [string], split, rest } where `rest` says text was left over.
 */
export function flowParagraph(paragraph, widthOf, widthFor) {
  return measuringWith(widthOf, () => {
    const prepared = prepareWithSegments(paragraph, FONT, { whiteSpace: 'pre-wrap' }), lines = [];
    let cursor, split = false;
    for (let n = 0; ; n++) {
      const max = widthFor(n);
      if (max === null) return { lines, split, rest: layoutNextLine(prepared, 1e9, cursor) !== null };
      const line = max > 0 ? layoutNextLine(prepared, max, cursor) : undefined;
      if (line === null) return { lines, split, rest: false };
      // a line too narrow for the next word stays empty rather than cutting the word
      if (!line || line.end.graphemeIndex > 0) { lines.push(''); continue; }
      cursor = line.end;
      lines.push(line.text);
    }
  });
}
