// Anti-aliased filling of outlines, and signed distance fields for outlines, glows and bevels.

/**
 * A coverage accumulator (exact signed area, non-zero winding). Add closed polygons with line(),
 * then finish() returns a Float32Array(w*h) of coverage 0..1.
 */
export function rasterizer(w, h) {
  const stride = w + 2, acc = new Float32Array(stride * h);
  // one edge that lies within 0 <= x <= w
  const draw = (x0, y0, x1, y1) => {
    if (Math.abs(y0 - y1) < 1e-9) return;
    let dir = 1;
    if (y0 > y1) { let t = x0; x0 = x1; x1 = t; t = y0; y0 = y1; y1 = t; dir = -1; }
    if (y1 <= 0 || y0 >= h) return;
    const dxdy = (x1 - x0) / (y1 - y0);
    let x = y0 < 0 ? x0 - y0 * dxdy : x0;
    for (let y = Math.max(0, Math.floor(y0)), end = Math.min(h, Math.ceil(y1)); y < end; y++) {
      const row = y * stride, dy = Math.min(y + 1, y1) - Math.max(y, y0), next = x + dxdy * dy, d = dy * dir;
      const lo = Math.max(0, Math.min(x, next)), hi = Math.min(w, Math.max(x, next)), i0 = Math.floor(lo), i1 = Math.ceil(hi);
      if (i1 <= i0 + 1) {
        const mid = (lo + hi) / 2 - i0;
        acc[row + i0] += d - d * mid; acc[row + i0 + 1] += d * mid;
      } else {
        const s = 1 / (hi - lo), f0 = lo - i0, a0 = 0.5 * s * (1 - f0) * (1 - f0), f1 = hi - i1 + 1, am = 0.5 * s * f1 * f1;
        acc[row + i0] += d * a0;
        if (i1 === i0 + 2) acc[row + i0 + 1] += d * (1 - a0 - am);
        else {
          const a1 = s * (1.5 - f0);
          acc[row + i0 + 1] += d * (a1 - a0);
          for (let i = i0 + 2; i < i1 - 1; i++) acc[row + i] += d * s;
          acc[row + i1 - 1] += d * (1 - a1 - (i1 - i0 - 3) * s - am);
        }
        acc[row + i1] += d * am;
      }
      x = next;
    }
  };
  return {
    /** An edge in pixel coordinates; parts outside the left or right side are pushed onto that side. */
    line(x0, y0, x1, y1) {
      const cuts = [0, 1];
      for (const side of [0, w]) if ((x0 - side) * (x1 - side) < 0) cuts.push((side - x0) / (x1 - x0));
      cuts.sort((a, b) => a - b);
      for (let k = 0; k + 1 < cuts.length; k++) {
        const a = cuts[k], b = cuts[k + 1];
        draw(Math.min(w, Math.max(0, x0 + (x1 - x0) * a)), y0 + (y1 - y0) * a, Math.min(w, Math.max(0, x0 + (x1 - x0) * b)), y0 + (y1 - y0) * b);
      }
    },
    finish() {
      const out = new Float32Array(w * h);
      for (let y = 0; y < h; y++) for (let x = 0, sum = 0; x < w; x++) {
        sum += acc[y * stride + x];
        const v = Math.abs(sum);
        out[y * w + x] = v > 1 ? 1 : v < 1e-4 ? 0 : v;
      }
      return out;
    },
  };
}

/**
 * Turns outline commands into polygons. `map(x, y)` converts font units to pixels; curves are split finely
 * enough that the polygon stays within about a tenth of a pixel of the curve.
 */
export function flattenPath(path, map) {
  const polys = [];
  let poly = null, x = 0, y = 0;
  const to = (p) => { poly.push(p); [x, y] = p; };
  for (const cmd of path) {
    const [op] = cmd;
    if (op === 'M') { poly = []; polys.push(poly); to(map(cmd[1], cmd[2])); }
    else if (op === 'L') to(map(cmd[1], cmd[2]));
    else if (op === 'Q') {
      const [cx, cy] = map(cmd[1], cmd[2]), [ex, ey] = map(cmd[3], cmd[4]), sx = x, sy = y;
      const n = Math.min(64, Math.max(1, Math.ceil(Math.sqrt(Math.hypot(sx - 2 * cx + ex, sy - 2 * cy + ey) * 2.5))));
      for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t; to([u * u * sx + 2 * u * t * cx + t * t * ex, u * u * sy + 2 * u * t * cy + t * t * ey]); }
    } else if (op === 'C') {
      const [ax, ay] = map(cmd[1], cmd[2]), [bx, by] = map(cmd[3], cmd[4]), [ex, ey] = map(cmd[5], cmd[6]), sx = x, sy = y;
      const bend = Math.max(Math.hypot(sx - 2 * ax + bx, sy - 2 * ay + by), Math.hypot(ax - 2 * bx + ex, ay - 2 * by + ey));
      const n = Math.min(64, Math.max(1, Math.ceil(Math.sqrt(bend * 7.5))));
      for (let i = 1; i <= n; i++) {
        const t = i / n, u = 1 - t;
        to([u * u * u * sx + 3 * u * u * t * ax + 3 * u * t * t * bx + t * t * t * ex, u * u * u * sy + 3 * u * u * t * ay + 3 * u * t * t * by + t * t * t * ey]);
      }
    }
  }
  return polys;
}

// squared Euclidean distance transform along one line (Felzenszwalb and Huttenlocher)
function edt1d(f, n, d, v, z) {
  let k = 0;
  v[0] = 0; z[0] = -Infinity; z[1] = Infinity;
  for (let q = 1; q < n; q++) {
    let s = (f[q] + q * q - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]);
    while (s <= z[k]) { k--; s = (f[q] + q * q - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]); }
    v[++k] = q; z[k] = s; z[k + 1] = Infinity;
  }
  for (let q = 0, j = 0; q < n; q++) {
    while (z[j + 1] < q) j++;
    d[q] = (q - v[j]) * (q - v[j]) + f[v[j]];
  }
}

function edt(grid, w, h) {
  const n = Math.max(w, h), f = new Float64Array(n), d = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1);
  for (let x = 0; x < w; x++) {
    for (let y = 0; y < h; y++) f[y] = grid[y * w + x];
    edt1d(f, h, d, v, z);
    for (let y = 0; y < h; y++) grid[y * w + x] = d[y];
  }
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) f[x] = grid[y * w + x];
    edt1d(f, w, d, v, z);
    for (let x = 0; x < w; x++) grid[y * w + x] = d[x];
  }
  return grid;
}

/** Signed distance in pixels to the edge of a coverage plane: negative inside, positive outside. */
export function signedDistance(cov, w, h) {
  const FAR = 1e12, outer = new Float64Array(w * h), inner = new Float64Array(w * h);
  for (let i = 0; i < cov.length; i++) {
    const a = cov[i];
    outer[i] = a >= 0.999 ? 0 : a <= 0.001 ? FAR : Math.max(0, 0.5 - a) ** 2;
    inner[i] = a >= 0.999 ? FAR : a <= 0.001 ? 0 : Math.max(0, a - 0.5) ** 2;
  }
  edt(outer, w, h); edt(inner, w, h);
  const out = new Float32Array(w * h);
  for (let i = 0; i < out.length; i++) out[i] = Math.min(1e6, Math.sqrt(outer[i])) - Math.min(1e6, Math.sqrt(inner[i]));
  return out;
}
