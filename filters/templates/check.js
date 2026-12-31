// Acceptance checks for template output, a measure of how different two outputs look, and the session that prevents repeats.
import { luma, parseColor } from '../utils.js';
import { gauss, lab } from '../artkit.js';
import { limitSize, scale } from '../layout.js';
import { recipes, recipeId, parseRecipe, renderTemplate, analyzeSubject, SITE, VERSION } from './constructivist.js';

export const LIMITS = {
  stray: 0.004,       // share of pixels that no mix of the palette's inks explains
  pink: 0.03, black: 0.04, grey: 0.05,     // each part of the black-pink-grey formula must be present
  blank: 0.4,         // largest connected area of bare sheet
  subject: 0.06,      // share of the canvas the subject takes
  likeness: 0.6,      // correlation of the subject's tones before and after
  distance: 9,        // colour difference two outputs of one subject must keep (a new seed alone gives about 0.6 to 2.3)
  surface: 3,         // when only the texture varies: colour + surface difference
};

const sub3 = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot3 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
/** Distance (RGB) from a colour to everything the inks can mix to: their convex hull. */
function hullDistance(p, inks) {
  let x = inks[0], best = Infinity; for (const c of inks) { const d = sub3(p, c), v = dot3(d, d); if (v < best) { best = v; x = c; } }
  for (let it = 0; it < 24 && best > 1; it++) {     // walk towards the ink that helps most
    const r = sub3(p, x); let far = null, gain = 1e-3; for (const c of inks) { const v = dot3(r, sub3(c, x)); if (v > gain) { gain = v; far = c; } }
    if (!far) break; const d = sub3(far, x), t = Math.min(1, dot3(r, d) / dot3(d, d)); x = [x[0] + d[0] * t, x[1] + d[1] * t, x[2] + d[2] * t]; const e = sub3(p, x); best = dot3(e, e);
  }
  return Math.sqrt(best);
}

/** Checks one renderTemplate() result. Returns { pass, problems: [text], measures }. */
export function inspect(result, limits = {}) {
  const L = { ...LIMITS, ...limits }, { image: img, mask, tones, colors } = result, { width: w, height: h, data: d } = img, n = w * h, inks = [...new Set(Object.values(colors))].map(parseColor), lead = inks.find((c) => Math.max(...c) - Math.min(...c) > 60), ground = parseColor(colors.paper);
  const step = Math.max(1, Math.floor(Math.sqrt(n / 40000))), share = { pink: 0, black: 0, grey: 0 }; let stray = 0, m = 0;
  for (let y = step >> 1; y < h; y += step) for (let x = step >> 1; x < w; x += step) {
    const j = (y * w + x) * 4, p = [d[j], d[j + 1], d[j + 2]], chroma = Math.max(...p) - Math.min(...p); m++;
    if (hullDistance(p, inks) > 24) stray++;     // 24 leaves room for paper grain
    if (lead && chroma > 60) share.pink++; else if (luma(...p) < 90) share.black++; else share.grey++;
  }
  for (const k in share) share[k] /= m;
  // bare sheet: tiles that show nothing but the ground colour, joined into areas
  const T = Math.max(6, Math.round(Math.min(w, h) / 40)), W = Math.floor(w / T), H = Math.floor(h / T), bare = new Uint8Array(W * H);
  for (let ty = 0; ty < H; ty++) for (let tx = 0; tx < W; tx++) { let ok = 1; for (let y = 1; y < T && ok; y += 2) for (let x = 1; x < T; x += 2) { const i = (ty * T + y) * w + tx * T + x, j = i * 4; if (mask[i] > 0.5 || Math.hypot(d[j] - ground[0], d[j + 1] - ground[1], d[j + 2] - ground[2]) > 70) { ok = 0; break; } } bare[ty * W + tx] = ok; }
  let blank = 0; for (let s = 0; s < bare.length; s++) if (bare[s]) { const stack = [s]; let size = 0; bare[s] = 0; while (stack.length) { const i = stack.pop(), x = i % W; size++; for (const q of [x ? i - 1 : -1, x < W - 1 ? i + 1 : -1, i - W, i + W]) if (q >= 0 && q < bare.length && bare[q]) { bare[q] = 0; stack.push(q); } } blank = Math.max(blank, size / bare.length); }
  // subject: size, and whether its light and dark still follow the source
  const lum = new Float32Array(n); for (let i = 0; i < n; i++) lum[i] = luma(d[i * 4], d[i * 4 + 1], d[i * 4 + 2]) / 255;
  // both are blurred inside the subject only, so the sticker border and the shapes around it do not count
  const s = Math.min(w, h) / 70, area = gauss(mask, w, h, s), within = (p) => gauss(p.map((v, i) => v * mask[i]), w, h, s).map((v, i) => v / Math.max(0.01, area[i])), a = within(lum), b = within(tones); let c = 0, sa = 0, sb = 0, saa = 0, sbb = 0, sab = 0;
  for (let i = 0; i < n; i += 3) if (mask[i] > 0.9) { c++; sa += a[i]; sb += b[i]; saa += a[i] * a[i]; sbb += b[i] * b[i]; sab += a[i] * b[i]; }
  const va = saa / c - (sa / c) ** 2, vb = sbb / c - (sb / c) ** 2, likeness = c && vb > 1e-3 ? (sab / c - sa * sb / c / c) / Math.sqrt(Math.max(1e-9, va * vb)) : 1;     // one flat tone has nothing to compare
  const measures = { stray: stray / m, ...share, blank, subject: c * 3 / n, likeness }, problems = [], pc = (v) => `${(v * 100).toFixed(1)}%`;
  if (measures.stray > L.stray) problems.push(`stray colours on ${pc(measures.stray)} of the picture`);
  for (const k of ['pink', 'black', 'grey']) if (share[k] < L[k]) problems.push(`too little ${k} (${pc(share[k])})`);
  if (blank > L.blank) problems.push(`${pc(blank)} of the sheet is one empty area`);
  if (measures.subject < L.subject) problems.push(`subject takes only ${pc(measures.subject)}`);
  if (likeness < L.likeness) problems.push(`subject hard to recognise (likeness ${likeness.toFixed(2)})`);
  for (const k in measures) measures[k] = +measures[k].toFixed(4);
  return { pass: !problems.length, problems, measures };
}

const GRID = 24, BANDS = 4, DIRS = 4;
/**
 * Small summary of a picture, enough to say how alike two outputs look: 24 x 24 Lab colours, then the printed surface
 * (how much detail there is at four sizes, and in which of four directions it runs).
 */
export function signature(img) {
  const s = scale(limitSize(img, 192), GRID, GRID), out = new Int16Array(GRID * GRID * 3 + BANDS + DIRS);
  for (let i = 0; i < GRID * GRID; i++) { const c = lab(s.data[i * 4], s.data[i * 4 + 1], s.data[i * 4 + 2]); for (let k = 0; k < 3; k++) out[i * 3 + k] = Math.round(c[k]); }
  const q = Math.min(1, 600 / Math.min(img.width, img.height)), m = q < 1 ? scale(img, img.width * q, img.height * q) : img, w = m.width, h = m.height, n = w * h, L = new Float32Array(n);
  for (let i = 0; i < n; i++) L[i] = luma(m.data[i * 4], m.data[i * 4 + 1], m.data[i * 4 + 2]);
  let fine = L; const dirs = new Float64Array(DIRS);
  for (let k = 0; k < BANDS; k++) { const wide = gauss(L, w, h, 1.2 * 1.6 ** (k + 0.5)); let e = 0; for (let i = 0; i < n; i += 2) e += Math.abs(fine[i] - wide[i]); out[GRID * GRID * 3 + k] = Math.round(e / n * 2 * 10); fine = wide; }
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x += 2) { const i = y * w + x, gx = L[i + 1] - L[i - 1], gy = L[i + w] - L[i - w], g = Math.hypot(gx, gy); if (g > 40) dirs[Math.round((Math.atan2(gy, gx) / Math.PI + 1) * DIRS) % DIRS] += g; }
  const sum = dirs.reduce((a, b) => a + b, 0) || 1; for (let k = 0; k < DIRS; k++) out[GRID * GRID * 3 + BANDS + k] = Math.round(dirs[k] / sum * 1000);
  return out;
}
/** { colour, surface, total }: colour is a mean delta E; surface is scaled so that a new screen counts about as much as a new layout detail. */
export function compare(a, b) {
  const n = GRID * GRID * 3; let c = 0, s = 0, d = 0;
  for (let i = 0; i < n; i += 3) c += Math.hypot(a[i] - b[i], a[i + 1] - b[i + 1], a[i + 2] - b[i + 2]);
  for (let k = 0; k < BANDS; k++) s += Math.abs(a[n + k] - b[n + k]) / 10; for (let k = 0; k < DIRS; k++) d += Math.abs(a[n + BANDS + k] - b[n + BANDS + k]) / 1000;
  const colour = c / (n / 3), surface = s * 1 + d * 20; return { colour, surface, total: colour + surface };
}

/** Short stable fingerprint of a picture's pixels, so a subject is recognised under any file name. */
export function pictureId(img) {
  let a = 0x811c9dc5, b = 0x1b873593; const d = img.data;
  for (let i = 0; i < d.length; i++) { a = Math.imul(a ^ d[i], 16777619); if (i % 4 === 0) b = Math.imul(b ^ (d[i] + i), 2654435761); }
  return ((a >>> 0).toString(16).padStart(8, '0') + (b >>> 0).toString(16).padStart(8, '0')).slice(0, 12);
}

/**
 * Remembers what has been made. A recipe is never repeated for the same subject and size, and an output that looks too much
 * like an earlier one of the same subject is refused. toJSON() / createSession(json) carry it from one run to the next.
 */
export function createSession(saved = null) {
  const entries = saved?.entries ? saved.entries.map((e) => ({ ...e })) : [], sigs = new Map();
  const sig = (e) => { if (!sigs.has(e)) sigs.set(e, Int16Array.from(e.signature)); return sigs.get(e); };
  return {
    entries,
    used: (subject) => entries.filter((e) => e.subject === subject).map((e) => parseRecipe(e.recipe)),
    has: (subject, recipe, size) => entries.some((e) => e.subject === subject && e.recipe === recipeId(recipe) && e.size === size && e.version === VERSION),
    /** { distance, recipe } of the nearest earlier output of this subject, or null. measure: 'colour' | 'total' */
    nearest(subject, s, measure = 'colour') { let best = null; for (const e of entries) if (e.subject === subject) { const distance = compare(s, sig(e))[measure]; if (!best || distance < best.distance) best = { distance, recipe: e.recipe }; } return best; },
    add(subject, recipe, size, s, extra = {}) { const e = { subject, recipe: recipeId(recipe), size, version: VERSION, ...extra, signature: [...s] }; entries.push(e); sigs.set(e, s); return e; },
    toJSON: () => ({ family: 'constructivist', version: VERSION, entries }),
  };
}

/**
 * Makes a set for one subject: plans, renders, checks, and replaces anything that fails a check or repeats an earlier output.
 * `templates` renders exactly those recipes instead, and only reports what a check finds.
 * Yields { ...renderTemplate result, checks, distance } for accepted outputs and { rejected, why } for the others.
 */
export function* renderSet(img, { count = 8, seed = 1, vary, fixed, allowOffPalette = false, width = 1200, height = 1200, as = null, session = createSession(), limits = {}, subjectId = pictureId(img), templates = null } = {}) {
  const sub = analyzeSubject(img, { as }), size = `${width}x${height}`, textureOnly = !templates && vary?.length === 1 && vary[0] === 'texture', measure = textureOnly ? 'total' : 'colour', minimum = textureOnly ? limits.surface ?? LIMITS.surface : limits.distance ?? LIMITS.distance; let made = 0, tries = 0;
  const source = templates ? templates.map((t) => parseRecipe(t, { seed: 51 + seed })) : recipes({ seed, vary, fixed, avoid: session.used(subjectId), allowOffPalette });
  for (const recipe of source) {
    if (made === count && !templates) return; if (!templates && tries++ > count * 4 + 12) return;
    if (session.has(subjectId, recipe, size)) { yield { rejected: recipeId(recipe), why: 'already made in this session' }; continue; }
    const r = renderTemplate(sub, recipe, { width, height, allowOffPalette }), checks = inspect(r, limits), s = signature(r.image), near = session.nearest(subjectId, s, measure), alike = near && near.distance < minimum ? `looks like ${near.recipe} (difference ${near.distance.toFixed(1)}, needs ${minimum})` : null;
    if (!templates && !checks.pass) { yield { rejected: r.id, why: checks.problems.join('; ') }; continue; }
    if (alike) { if (!templates) { yield { rejected: r.id, why: alike }; continue; } checks.problems.push(alike); checks.pass = false; }     // asked for by name: made, but reported
    session.add(subjectId, recipe, size, s); made++;
    yield { ...r, checks, distance: near ? +near.distance.toFixed(2) : null, nearest: near?.recipe ?? null, subjectId };
  }
}
export { SITE };
