// Reads TrueType and OpenType fonts (.ttf, .otf, .ttc): character map, metrics, kerning and glyph outlines
// (both TrueType "glyf" and PostScript "CFF"). No dependencies; works in Node and in the browser.
// Outlines are lists of commands in font units with y pointing up:
//   ['M', x, y] ['L', x, y] ['Q', cx, cy, x, y] ['C', c1x, c1y, c2x, c2y, x, y] ['Z']

const MAX_DEPTH = 10;

/** Parses font bytes (ArrayBuffer, Uint8Array or Buffer). For a .ttc collection, `index` picks the face. */
export function parseFont(bytes, { index = 0 } = {}) {
  const u8 = bytes instanceof ArrayBuffer ? new Uint8Array(bytes) : bytes;
  if (!ArrayBuffer.isView(u8) || u8.byteLength < 12) throw new Error('parseFont needs the bytes of a .ttf, .otf or .ttc file');
  const view = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
  const u16 = (o) => view.getUint16(o), i16 = (o) => view.getInt16(o), u32 = (o) => view.getUint32(o);
  const tagAt = (o) => String.fromCharCode(u8[o], u8[o + 1], u8[o + 2], u8[o + 3]);

  let base = 0;
  const signature = tagAt(0);
  if (signature === 'wOFF' || signature === 'wOF2') throw new Error('WOFF and WOFF2 web fonts are not supported; use the .ttf or .otf version');
  if (signature === 'ttcf') {
    const count = u32(8);
    if (index < 0 || index >= count) throw new Error(`This collection has ${count} faces; index ${index} is out of range`);
    base = u32(12 + index * 4);
  } else if (!(u32(0) === 0x00010000 || signature === 'OTTO' || signature === 'true')) throw new Error('Not a TrueType or OpenType font');

  const tables = {};
  for (let i = 0, n = u16(base + 4); i < n; i++) {
    const rec = base + 12 + i * 16;
    tables[tagAt(rec)] = { offset: u32(rec + 8), length: u32(rec + 12) };
  }
  const need = (tag) => { const t = tables[tag]; if (!t) throw new Error(`Font has no "${tag}" table`); return t.offset; };

  const head = need('head'), hhea = need('hhea'), hmtx = need('hmtx'), maxp = need('maxp');
  const unitsPerEm = u16(head + 18) || 1000, numGlyphs = u16(maxp + 4), numHMetrics = u16(hhea + 34);
  const os2 = tables['OS/2']?.offset;
  const ascender = i16(hhea + 4), descender = i16(hhea + 6);
  const capHeight = os2 !== undefined && u16(os2) >= 2 ? i16(os2 + 88) : Math.round(unitsPerEm * 0.7);

  const lookup = readCmap(need('cmap'));
  const names = tables.name ? readNames(tables.name.offset) : {};
  const outlines = tables['CFF '] ? cffOutlines(tables['CFF '].offset) : tables.glyf ? glyfOutlines(need('loca'), need('glyf'), i16(head + 50)) : null;
  if (!outlines) throw new Error('Font has no vector outlines (colour or bitmap-only fonts such as most emoji fonts are not supported)');
  const kerning = tables.GPOS ? gposKerning(tables.GPOS.offset) : null;
  const legacy = tables.kern ? kernTable(tables.kern.offset) : null;
  const gsub = tables.GSUB ? gsubTable(tables.GSUB.offset) : null;

  const cache = new Map();
  return {
    family: names[16] || names[1] || 'unknown', subfamily: names[17] || names[2] || '', copyright: names[0] || '',
    unitsPerEm, numGlyphs, ascender, descender, capHeight, outlines: tables['CFF '] ? 'cff' : 'truetype',
    /** Glyph id for a Unicode code point, 0 when the font does not have it. */
    glyphFor(cp) { const g = lookup(cp); return g < numGlyphs ? g : 0; },
    has(cp) { return this.glyphFor(cp) !== 0; },
    /** Advance width in font units. */
    advance(gid) { return u16(hmtx + Math.min(gid, numHMetrics - 1) * 4); },
    /** Kerning adjustment between two glyphs, in font units. */
    kern(left, right) { const g = kerning ? kerning(left, right) : null; return g ?? (legacy ? legacy.get(left * 65536 + right) || 0 : 0); },
    /**
     * Applies the font's glyph substitutions (ligatures, contextual and stylistic alternates, vertical forms) for the
     * given OpenType feature tags. Returns [{ gid, at }], where `at` is the index of the first input glyph it came from.
     */
    substitute(gids, features) {
      const run = gids.map((gid, at) => ({ gid, at }));
      return gsub ? gsub(run, features) : run;
    },
    /** Outline commands of a glyph (cached; do not modify). */
    path(gid) {
      let p = cache.get(gid);
      if (!p) { p = gid >= 0 && gid < numGlyphs ? outlines(gid) : []; cache.set(gid, p); }
      return p;
    },
  };

  // ---- names and character map ----

  function readNames(t) {
    const out = {}, rank = {}, count = u16(t + 2), strings = t + u16(t + 4);
    for (let i = 0; i < count; i++) {
      const r = t + 6 + i * 12, platform = u16(r), language = u16(r + 4), id = u16(r + 6), len = u16(r + 8), at = strings + u16(r + 10);
      if (platform !== 3 && platform !== 1) continue;
      const score = platform === 3 ? (language === 0x409 ? 3 : 2) : 1;
      if ((rank[id] || 0) >= score) continue;
      let s = '';
      if (platform === 3) for (let k = 0; k + 1 < len; k += 2) s += String.fromCharCode(u16(at + k));
      else for (let k = 0; k < len; k++) s += String.fromCharCode(u8[at + k]);
      out[id] = s; rank[id] = score;
    }
    return out;
  }

  function readCmap(t) {
    const count = u16(t + 2);
    let best = null, bestScore = 0;
    for (let i = 0; i < count; i++) {
      const platform = u16(t + 4 + i * 8), encoding = u16(t + 6 + i * 8), at = t + u32(t + 8 + i * 8), format = u16(at);
      const unicode = platform === 0 || (platform === 3 && (encoding === 1 || encoding === 10));
      const symbol = platform === 3 && encoding === 0;
      if (!(unicode || symbol) || ![0, 4, 6, 12].includes(format)) continue;
      const score = (unicode ? 100 : 10) + (format === 12 ? 4 : format === 4 ? 3 : 1);
      if (score > bestScore) { best = { at, format, symbol }; bestScore = score; }
    }
    if (!best) throw new Error('Font has no Unicode character map');
    const { at, format, symbol } = best;
    let find;
    if (format === 12) {
      const groups = u32(at + 12);
      find = (cp) => {
        let lo = 0, hi = groups - 1;
        while (lo <= hi) {
          const mid = (lo + hi) >> 1, g = at + 16 + mid * 12;
          if (cp < u32(g)) hi = mid - 1; else if (cp > u32(g + 4)) lo = mid + 1; else return u32(g + 8) + (cp - u32(g));
        }
        return 0;
      };
    } else if (format === 4) {
      const segs = u16(at + 6) / 2, ends = at + 14, starts = ends + segs * 2 + 2, deltas = starts + segs * 2, ranges = deltas + segs * 2;
      find = (cp) => {
        if (cp > 0xffff) return 0;
        let lo = 0, hi = segs - 1;
        while (lo < hi) { const mid = (lo + hi) >> 1; if (u16(ends + mid * 2) < cp) lo = mid + 1; else hi = mid; }
        const start = u16(starts + lo * 2);
        if (cp < start || cp > u16(ends + lo * 2)) return 0;
        const delta = u16(deltas + lo * 2), range = u16(ranges + lo * 2);
        if (!range) return (cp + delta) & 0xffff;
        const g = u16(ranges + lo * 2 + range + (cp - start) * 2);
        return g ? (g + delta) & 0xffff : 0;
      };
    } else if (format === 6) {
      const first = u16(at + 6), n = u16(at + 8);
      find = (cp) => (cp >= first && cp < first + n ? u16(at + 10 + (cp - first) * 2) : 0);
    } else find = (cp) => (cp < 256 ? u8[at + 6 + cp] : 0);
    return symbol ? (cp) => find(cp) || (cp < 256 ? find(0xf000 + cp) : 0) : find;
  }

  // ---- kerning ----

  function kernTable(t) {
    const map = new Map();
    if (u16(t) !== 0) return map;
    let at = t + 4;
    for (let i = 0, n = u16(t + 2); i < n; i++) {
      const length = u16(at + 2), coverage = u16(at + 4);
      if (coverage >> 8 === 0 && coverage & 1) for (let k = 0, pairs = u16(at + 6); k < pairs; k++) {
        const r = at + 14 + k * 6;
        map.set(u16(r) * 65536 + u16(r + 2), i16(r + 4));
      }
      at += length;
    }
    return map;
  }

  function coverageIndex(t, gid) {
    const format = u16(t), n = u16(t + 2);
    let lo = 0, hi = n - 1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (format === 1) {
        const g = u16(t + 4 + mid * 2);
        if (gid < g) hi = mid - 1; else if (gid > g) lo = mid + 1; else return mid;
      } else {
        const r = t + 4 + mid * 6;
        if (gid < u16(r)) hi = mid - 1; else if (gid > u16(r + 2)) lo = mid + 1; else return u16(r + 4) + gid - u16(r);
      }
    }
    return -1;
  }

  function classOf(t, gid) {
    if (u16(t) === 1) { const start = u16(t + 2), n = u16(t + 4); return gid >= start && gid < start + n ? u16(t + 6 + (gid - start) * 2) : 0; }
    let lo = 0, hi = u16(t + 2) - 1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1, r = t + 4 + mid * 6;
      if (gid < u16(r)) hi = mid - 1; else if (gid > u16(r + 2)) lo = mid + 1; else return u16(r + 4);
    }
    return 0;
  }

  /** Horizontal pair adjustment from the GPOS "kern" feature; null when the table has none. */
  function gposKerning(t) {
    const features = t + u16(t + 6), lookups = t + u16(t + 8), wanted = new Set();
    for (let i = 0, n = u16(features); i < n; i++) {
      if (tagAt(features + 2 + i * 6) !== 'kern') continue;
      const f = features + u16(features + 6 + i * 6);
      for (let k = 0, m = u16(f + 2); k < m; k++) wanted.add(u16(f + 4 + k * 2));
    }
    const lists = [];
    for (const li of [...wanted].sort((a, b) => a - b)) {
      const l = lookups + u16(lookups + 2 + li * 2), subs = [];
      for (let k = 0, m = u16(l + 4); k < m; k++) {
        let at = l + u16(l + 6 + k * 2), type = u16(l);
        if (type === 9) { type = u16(at + 2); at += u32(at + 4); }
        if (type === 2) subs.push(at);
      }
      if (subs.length) lists.push(subs);
    }
    if (!lists.length) return null;
    const size = (f) => { let n = 0; for (let b = f; b; b >>= 1) n += b & 1; return n * 2; };
    const xAdvance = (at, format) => (format & 4 ? i16(at + size(format & 3)) : 0);
    const pair = (at, left, right) => {
      const format = u16(at), ci = coverageIndex(at + u16(at + 2), left);
      if (ci < 0) return null;
      const f1 = u16(at + 4), f2 = u16(at + 6);
      if (format === 1) {
        const set = at + u16(at + 10 + ci * 2), step = 2 + size(f1) + size(f2);
        let lo = 0, hi = u16(set) - 1;
        while (lo <= hi) {
          const mid = (lo + hi) >> 1, r = set + 2 + mid * step, g = u16(r);
          if (right < g) hi = mid - 1; else if (right > g) lo = mid + 1; else return xAdvance(r + 2, f1);
        }
        return null;
      }
      const c1 = classOf(at + u16(at + 8), left), c2 = classOf(at + u16(at + 10), right), n1 = u16(at + 12), n2 = u16(at + 14);
      if (c1 >= n1 || c2 >= n2) return null;
      return xAdvance(at + 16 + (c1 * n2 + c2) * (size(f1) + size(f2)), f1);
    };
    return (left, right) => {
      let total = 0;
      for (const subs of lists) for (const at of subs) { const v = pair(at, left, right); if (v !== null) { total += v; break; } }
      return total;
    };
  }

  // ---- glyph substitution ----

  function gsubTable(t) {
    const features = t + u16(t + 6), lookups = t + u16(t + 8), total = u16(lookups), cache = new Map();
    const lookupsFor = (tags) => {
      const set = new Set();
      for (let i = 0, n = u16(features); i < n; i++) {
        if (!tags.includes(tagAt(features + 2 + i * 6))) continue;
        const f = features + u16(features + 6 + i * 6);
        for (let k = 0, m = u16(f + 2); k < m; k++) set.add(u16(f + 4 + k * 2));
      }
      return [...set].sort((a, b) => a - b);
    };
    const lookup = (i) => {
      let l = cache.get(i);
      if (!l) {
        const at = lookups + u16(lookups + 2 + i * 2);
        l = [];
        for (let k = 0, m = u16(at + 4); k < m; k++) {
          let sub = at + u16(at + 6 + k * 2), type = u16(at);
          if (type === 7) { type = u16(sub + 2); sub += u32(sub + 4); }
          l.push([type, sub]);
        }
        cache.set(i, l);
      }
      return l;
    };

    /** Tries one lookup at position i; returns how many glyphs to move on, or 0 if nothing applied. */
    const applyAt = (run, i, index, depth) => {
      if (index >= total || depth > MAX_DEPTH || i >= run.length) return 0;
      const gid = run[i].gid;
      for (const [type, at] of lookup(index)) {
        const format = u16(at);
        if (type === 5 || type === 6) { const n = context(run, i, at, type === 6, depth); if (n) return n; continue; }
        const ci = coverageIndex(at + u16(at + 2), gid);
        if (ci < 0) continue;
        if (type === 1) { run[i] = { gid: format === 1 ? (gid + i16(at + 4)) & 0xffff : u16(at + 6 + ci * 2), at: run[i].at }; return 1; }
        if (type === 2) {
          const seq = at + u16(at + 6 + ci * 2), count = u16(seq);
          run.splice(i, 1, ...Array.from({ length: count }, (_, k) => ({ gid: u16(seq + 2 + k * 2), at: run[i].at })));
          return count || 1;
        }
        if (type === 3) { const set = at + u16(at + 6 + ci * 2); if (u16(set)) { run[i] = { gid: u16(set + 2), at: run[i].at }; return 1; } }
        if (type === 4) {
          const set = at + u16(at + 6 + ci * 2);
          for (let k = 0, n = u16(set); k < n; k++) {
            const lig = set + u16(set + 2 + k * 2), count = u16(lig + 2);
            if (i + count > run.length) continue;
            let match = true;
            for (let c = 1; c < count && match; c++) match = run[i + c].gid === u16(lig + 4 + (c - 1) * 2);
            if (match) { run.splice(i, count, { gid: u16(lig), at: run[i].at }); return 1; }
          }
        }
      }
      return 0;
    };

    /** Contextual and chained contextual rules (formats 1 glyphs, 2 classes, 3 coverage tables). */
    function context(run, i, at, chained, depth) {
      const format = u16(at), gid = run[i].gid;
      // test(k, value) checks the glyph at run position k against one entry of a rule
      const matches = (values, from, step, test) => values.every((v, n) => { const g = run[from + n * step]; return g !== undefined && test(g.gid, v); });
      const list = (o, count) => Array.from({ length: count }, (_, n) => u16(o + n * 2));
      const fire = (records, count, length) => {
        const before = run.length;
        for (let n = 0; n < count; n++) applyAt(run, i + u16(records + n * 4), u16(records + n * 4 + 2), depth + 1);
        return Math.max(1, length + run.length - before);
      };
      if (format === 3) {
        let o = at + 2, back = [], ahead = [], input, count;
        if (chained) {
          back = list(o + 2, u16(o)); o += 2 + back.length * 2;
          input = list(o + 2, u16(o)); o += 2 + input.length * 2;
          ahead = list(o + 2, u16(o)); o += 2 + ahead.length * 2;
          count = u16(o); o += 2;
        } else {
          count = u16(o + 2); input = list(o + 4, u16(o)); o += 4 + input.length * 2;
        }
        const covered = (g, off) => coverageIndex(at + off, g) >= 0;
        if (!matches(input, i, 1, covered) || !matches(back, i - 1, -1, covered) || !matches(ahead, i + input.length, 1, covered)) return 0;
        return fire(o, count, input.length);
      }
      if (coverageIndex(at + u16(at + 2), gid) < 0) return 0;
      let classes = null, setIndex, o = at + 4;
      if (format === 1) setIndex = coverageIndex(at + u16(at + 2), gid);
      else {
        classes = chained ? [at + u16(at + 4), at + u16(at + 6), at + u16(at + 8)] : [0, at + u16(at + 4), 0];
        o = at + (chained ? 10 : 6);
        setIndex = classOf(classes[1], gid);
      }
      if (setIndex >= u16(o)) return 0;
      const setOffset = u16(o + 2 + setIndex * 2);
      if (!setOffset) return 0;
      const set = at + setOffset;
      const same = (k) => (g, v) => (classes ? classOf(classes[k], g) === v : g === v);
      for (let r = 0, n = u16(set); r < n; r++) {
        let q = set + u16(set + 2 + r * 2), back = [], ahead = [], input, count;
        if (chained) {
          back = list(q + 2, u16(q)); q += 2 + back.length * 2;
          const inputs = u16(q); input = list(q + 2, inputs - 1); q += 2 + (inputs - 1) * 2;
          ahead = list(q + 2, u16(q)); q += 2 + ahead.length * 2;
          count = u16(q); q += 2;
        } else {
          const inputs = u16(q); count = u16(q + 2); input = list(q + 4, inputs - 1); q += 4 + (inputs - 1) * 2;
        }
        if (matches(input, i + 1, 1, same(1)) && matches(back, i - 1, -1, same(0)) && matches(ahead, i + input.length + 1, 1, same(2))) return fire(q, count, input.length + 1);
      }
      return 0;
    }

    return (run, tags) => {
      for (const index of lookupsFor(tags)) for (let i = 0, guard = run.length * 4 + 16; i < run.length && guard-- > 0;) i += applyAt(run, i, index, 0) || 1;
      return run;
    };
  }

  // ---- TrueType outlines ----

  function glyfOutlines(loca, glyf, longLoca) {
    const offsetOf = (g) => (longLoca ? u32(loca + g * 4) : u16(loca + g * 2) * 2);
    const points = (gid, depth) => {
      const from = offsetOf(gid), to = offsetOf(gid + 1);
      if (to <= from) return [];
      let at = glyf + from;
      const contours = i16(at);
      at += 10;
      if (contours < 0) return composite(at, depth);
      const ends = [];
      for (let i = 0; i < contours; i++, at += 2) ends.push(u16(at));
      const total = contours ? ends[contours - 1] + 1 : 0;
      at += 2 + u16(at);
      const flags = new Uint8Array(total);
      for (let i = 0; i < total; i++) {
        const f = u8[at++]; flags[i] = f;
        if (f & 8) for (let r = u8[at++]; r > 0 && i + 1 < total; r--) flags[++i] = f;
      }
      const axis = (short, same) => {
        const out = new Int32Array(total);
        for (let i = 0, v = 0; i < total; i++) {
          if (flags[i] & short) { const d = u8[at++]; v += flags[i] & same ? d : -d; }
          else if (!(flags[i] & same)) { v += i16(at); at += 2; }
          out[i] = v;
        }
        return out;
      };
      const xs = axis(2, 16), ys = axis(4, 32), out = [];
      for (let c = 0, s = 0; c < contours; c++) {
        const list = [];
        for (let i = s; i <= ends[c]; i++) list.push([xs[i], ys[i], flags[i] & 1]);
        s = ends[c] + 1;
        out.push(list);
      }
      return out;
    };
    const composite = (at, depth) => {
      if (depth >= MAX_DEPTH) return [];
      const out = [];
      let flags;
      do {
        flags = u16(at);
        const gid = u16(at + 2);
        at += 4;
        let dx = 0, dy = 0, a = 1, b = 0, c = 0, d = 1;
        if (flags & 1) { if (flags & 2) { dx = i16(at); dy = i16(at + 2); } at += 4; } else { if (flags & 2) { dx = view.getInt8(at); dy = view.getInt8(at + 1); } at += 2; }
        const fixed = (o) => i16(o) / 16384;
        if (flags & 8) { a = d = fixed(at); at += 2; }
        else if (flags & 64) { a = fixed(at); d = fixed(at + 2); at += 4; }
        else if (flags & 128) { a = fixed(at); b = fixed(at + 2); c = fixed(at + 4); d = fixed(at + 6); at += 8; }
        if (flags & 0x800) { const x = dx, y = dy; dx = a * x + c * y; dy = b * x + d * y; }
        if (gid < numGlyphs) for (const list of points(gid, depth + 1)) out.push(list.map(([x, y, on]) => [a * x + c * y + dx, b * x + d * y + dy, on]));
      } while (flags & 32);
      return out;
    };
    return (gid) => {
      const path = [];
      for (const list of points(gid, 0)) {
        const n = list.length;
        if (n < 2) continue;
        // start on a curve point, or half way between two control points
        let first = list.findIndex((p) => p[2]);
        const start = first >= 0 ? list[first] : [(list[0][0] + list[n - 1][0]) / 2, (list[0][1] + list[n - 1][1]) / 2];
        if (first < 0) first = n - 1;
        path.push(['M', start[0], start[1]]);
        let control = null;
        for (let k = 1; k <= n; k++) {
          const [x, y, on] = list[(first + k) % n];
          if (on) { path.push(control ? ['Q', control[0], control[1], x, y] : ['L', x, y]); control = null; }
          else { if (control) path.push(['Q', control[0], control[1], (control[0] + x) / 2, (control[1] + y) / 2]); control = [x, y]; }
        }
        if (control) path.push(['Q', control[0], control[1], start[0], start[1]]);
        path.push(['Z']);
      }
      return path;
    };
  }

  // ---- PostScript (CFF) outlines ----

  function cffOutlines(t) {
    const index = (at) => {
      const count = u16(at);
      if (!count) return { items: [], end: at + 2 };
      const size = u8[at + 2];
      const off = (i) => { let v = 0; for (let k = 0; k < size; k++) v = v * 256 + u8[at + 3 + i * size + k]; return v; };
      const data = at + 3 + (count + 1) * size - 1, items = [];
      for (let i = 0; i < count; i++) items.push([data + off(i), data + off(i + 1)]);
      return { items, end: data + off(count) };
    };
    const dict = ([from, to]) => {
      const out = {};
      let args = [];
      for (let at = from; at < to;) {
        const b = u8[at++];
        if (b <= 21) { out[b === 12 ? 1200 + u8[at++] : b] = args; args = []; }
        else if (b === 28) { args.push(i16(at)); at += 2; }
        else if (b === 29) { args.push(view.getInt32(at)); at += 4; }
        else if (b === 30) {
          let s = '';
          for (let done = false; !done && at < to;) {
            const byte = u8[at++];
            for (const n of [byte >> 4, byte & 15]) {
              if (n === 15) { done = true; break; }
              s += n < 10 ? n : ['.', 'E', 'E-', '', '-'][n - 10];
            }
          }
          args.push(parseFloat(s) || 0);
        } else if (b >= 32 && b <= 246) args.push(b - 139);
        else if (b >= 247 && b <= 250) args.push((b - 247) * 256 + u8[at++] + 108);
        else if (b >= 251 && b <= 254) args.push(-(b - 251) * 256 - u8[at++] - 108);
      }
      return out;
    };

    const names = index(t + u8[t + 2]), tops = index(names.end), strings = index(tops.end), globals = index(strings.end).items;
    const top = dict(tops.items[0]);
    const chars = index(t + top[17][0]).items;
    const localSubrs = (d) => {
      if (!d[18]) return [];
      const [size, offset] = d[18], priv = dict([t + offset, t + offset + size]);
      return priv[19] ? index(t + offset + priv[19][0]).items : [];
    };
    let subrsFor;
    if (top[1230]) {
      // CID-keyed (most CJK .otf files): each glyph picks one of several private dictionaries
      const fds = index(t + top[1236][0]).items.map((it) => localSubrs(dict(it))), sel = t + top[1237][0], format = u8[sel];
      subrsFor = (gid) => {
        if (format === 0) return fds[u8[sel + 1 + gid]] || [];
        let lo = 0, hi = u16(sel + 1) - 1;
        while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (u16(sel + 3 + mid * 3) <= gid) lo = mid; else hi = mid - 1; }
        return fds[u8[sel + 5 + lo * 3]] || [];
      };
    } else {
      const local = localSubrs(top);
      subrsFor = () => local;
    }
    const bias = (s) => (s.length < 1240 ? 107 : s.length < 33900 ? 1131 : 32768);
    // CFF units can differ from the em square (FontMatrix); bring them to font units
    const scale = top[1207] ? top[1207][0] * unitsPerEm : 1;

    return (gid) => {
      if (gid >= chars.length) return [];
      const path = [], stack = [], locals = subrsFor(gid);
      let x = 0, y = 0, stems = 0, widthSeen = false, open = false, finished = false, budget = 100000;
      const move = (dx, dy) => { if (open) path.push(['Z']); x += dx; y += dy; path.push(['M', x * scale, y * scale]); open = true; };
      const line = (dx, dy) => { x += dx; y += dy; path.push(['L', x * scale, y * scale]); };
      const curve = (a, b, c, d, e, f) => {
        const x1 = x + a, y1 = y + b, x2 = x1 + c, y2 = y1 + d;
        x = x2 + e; y = y2 + f;
        path.push(['C', x1 * scale, y1 * scale, x2 * scale, y2 * scale, x * scale, y * scale]);
      };
      // the first stack-clearing operator may carry the glyph width as an extra leading number
      const dropWidth = (extra) => { if (!widthSeen && extra) stack.shift(); widthSeen = true; };
      const run = ([from, to], depth) => {
        for (let at = from; at < to && !finished;) {
          if (--budget < 0) { finished = true; return; }
          const b = u8[at++];
          if (b >= 32 || b === 28) {
            if (b === 28) { stack.push(i16(at)); at += 2; }
            else if (b <= 246) stack.push(b - 139);
            else if (b <= 250) stack.push((b - 247) * 256 + u8[at++] + 108);
            else if (b <= 254) stack.push(-(b - 251) * 256 - u8[at++] - 108);
            else { stack.push(view.getInt32(at) / 65536); at += 4; }
            continue;
          }
          let i = 0;
          switch (b) {
            case 1: case 3: case 18: case 23: dropWidth(stack.length % 2); stems += stack.length >> 1; break;
            case 19: case 20: dropWidth(stack.length % 2); stems += stack.length >> 1; at += (stems + 7) >> 3; break;
            case 21: dropWidth(stack.length > 2); move(stack[0], stack[1]); break;
            case 22: dropWidth(stack.length > 1); move(stack[0], 0); break;
            case 4: dropWidth(stack.length > 1); move(0, stack[0]); break;
            case 5: for (; i + 1 < stack.length; i += 2) line(stack[i], stack[i + 1]); break;
            case 6: case 7: for (let h = b === 6; i < stack.length; i++, h = !h) line(h ? stack[i] : 0, h ? 0 : stack[i]); break;
            case 8: for (; i + 5 < stack.length; i += 6) curve(...stack.slice(i, i + 6)); break;
            case 24: for (; i + 7 < stack.length; i += 6) curve(...stack.slice(i, i + 6)); line(stack[i], stack[i + 1]); break;
            case 25: for (; i + 7 < stack.length; i += 2) line(stack[i], stack[i + 1]); curve(...stack.slice(i, i + 6)); break;
            case 26: { let dx = stack.length % 2 ? stack[i++] : 0; for (; i + 3 < stack.length; i += 4) { curve(dx, stack[i], stack[i + 1], stack[i + 2], 0, stack[i + 3]); dx = 0; } break; }
            case 27: { let dy = stack.length % 2 ? stack[i++] : 0; for (; i + 3 < stack.length; i += 4) { curve(stack[i], dy, stack[i + 1], stack[i + 2], stack[i + 3], 0); dy = 0; } break; }
            case 30: case 31:
              for (let h = b === 31; i + 3 < stack.length; i += 4, h = !h) {
                const last = stack.length - i === 5 ? stack[i + 4] : 0;
                if (h) curve(stack[i], 0, stack[i + 1], stack[i + 2], last, stack[i + 3]);
                else curve(0, stack[i], stack[i + 1], stack[i + 2], stack[i + 3], last);
              }
              break;
            case 10: case 29: {
              const subs = b === 10 ? locals : globals, sub = subs[stack.pop() + bias(subs)];
              if (sub && depth < MAX_DEPTH) run(sub, depth + 1);
              continue;
            }
            case 11: return;
            case 14: dropWidth(stack.length % 2); finished = true; break;
            case 12: {
              const op = u8[at++], s = stack;
              if (op === 35) { curve(s[0], s[1], s[2], s[3], s[4], s[5]); curve(s[6], s[7], s[8], s[9], s[10], s[11]); }
              else if (op === 34) { curve(s[0], 0, s[1], s[2], s[3], 0); curve(s[4], 0, s[5], -s[2], s[6], 0); }
              else if (op === 36) { curve(s[0], s[1], s[2], s[3], s[4], 0); curve(s[5], 0, s[6], s[7], s[8], -(s[1] + s[3] + s[7])); }
              else if (op === 37) {
                const dx = s[0] + s[2] + s[4] + s[6] + s[8], dy = s[1] + s[3] + s[5] + s[7] + s[9], wide = Math.abs(dx) > Math.abs(dy);
                curve(s[0], s[1], s[2], s[3], s[4], s[5]);
                curve(s[6], s[7], s[8], s[9], wide ? s[10] : -dx, wide ? -dy : s[10]);
              }
              break;
            }
            default: break;
          }
          stack.length = 0;
        }
      };
      run(chars[gid], 0);
      if (open) path.push(['Z']);
      return path;
    };
  }
}
