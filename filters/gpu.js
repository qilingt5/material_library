// WebGL2 renderer for real-time animation. Same parameters as the CPU modules, but every frame is one or two GPU passes.
//
//   const gpu = createGpu(canvas);                       // canvas size = output size
//   const a = gpu.createTexture(imageOrCanvasOrImageData);
//   gpu.render({ image: a, view: viewAt(t, {zoom:1}, {zoom:1.2}), tone: { duotone: {...}, vignette: {...} },
//                sweep: { t }, glitch: { ...randomize(7), frame } });
//   gpu.transition(a, b, t, { type: 'glitch' });
//
// What runs here: Ken Burns window, tone/colour (saturation, contrast, brightness, sepia, black-and-white, duotone,
// vignette), light sweep, the glitch effect and 10 transitions. Heavy *static* looks (parchment, halftone, engraving,
// oil paint, ...) are better baked once on the CPU and uploaded with createTexture(). Pixel-sort transitions are CPU only.
// Glitch plans come from the same seeded recipe as glitch.js, so a seed gives the same look family; they are not pixel-identical.
import { rng, clamp, parseColor } from './utils.js';
import { burstLevel, defaults as glitchDefaults } from './glitch.js';
import { ease } from './motion.js';

export const gpuTransitions = ['dissolve', 'wipe', 'slide', 'push', 'iris', 'blinds', 'pixelate', 'zoom', 'displace', 'glitch'];

export function gpuAvailable() {
  try { const c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(1, 1) : document.createElement('canvas'); return !!c.getContext('webgl2'); } catch { return false; }
}

/** Interpolates a Ken Burns window: returns { x, y, zoom } at t (0..1). */
export function viewAt(t, from = { x: 0.5, y: 0.5, zoom: 1 }, to = { x: 0.5, y: 0.5, zoom: 1.12 }, e = 'inOut') {
  const k = (typeof e === 'function' ? e : ease[e] || ease.inOut)(clamp(t, 0, 1)), L = (a, b) => a + (b - a) * k;
  return { x: L(from.x ?? 0.5, to.x ?? 0.5), y: L(from.y ?? 0.5, to.y ?? 0.5), zoom: Math.max(1, L(from.zoom ?? 1, to.zoom ?? 1)) };
}

const VERT = `#version 300 es
in vec2 aPos; out vec2 vTex;
void main(){ vTex = vec2(aPos.x*0.5+0.5, 0.5-aPos.y*0.5); gl_Position = vec4(aPos,0.,1.); }`;

const HEAD = `#version 300 es
precision highp float; precision highp int;
in vec2 vTex; out vec4 oColor;
const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);
float sm(float t){ return t*t*(3.0-2.0*t); }
float hash11(float n){ return fract(sin(n*127.1)*43758.5453); }
float hash21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7)))*43758.5453); }
`;

const BASE_FRAG = HEAD + `
uniform sampler2D uTex; uniform vec4 uWin; uniform vec2 uSize;
uniform float uSat, uContrast, uBright, uSepia, uBw, uDuo, uDuoContrast;
uniform vec3 uDuoA, uDuoB;
uniform float uVigStrength, uVigRadius, uVigSoft; uniform vec3 uVigColor;
uniform float uSweepOn, uSweepT, uSweepAngle, uSweepW, uSweepStrength, uSweepSoft; uniform vec3 uSweepColor;
void main(){
  vec2 uv = uWin.xy + vTex*uWin.zw;
  vec3 c = texture(uTex, uv).rgb;
  float l = dot(c, LUMA);
  c = mix(vec3(l), c, uSat);
  c = (c - 0.5)*uContrast + 0.5 + uBright;
  vec3 sp = vec3(dot(c, vec3(.393,.769,.189)), dot(c, vec3(.349,.686,.168)), dot(c, vec3(.272,.534,.131)));
  c = mix(c, sp, uSepia);
  c = mix(c, vec3(dot(c, LUMA)), uBw);
  float tt = clamp((dot(c, LUMA) - 0.5)*uDuoContrast + 0.5, 0., 1.);
  c = mix(c, mix(uDuoA, uDuoB, tt), uDuo);
  if (uVigStrength > 0.) {
    float d = length((vTex - 0.5)*uSize) / (0.5*length(uSize));
    float t = clamp((d - uVigRadius*0.5)/max(0.01, uVigSoft), 0., 1.);
    c = mix(c, uVigColor, t*t*(3.-2.*t)*uVigStrength);
  }
  if (uSweepOn > 0.5) {
    float a = radians(uSweepAngle), ca = cos(a), sa = sin(a);
    float span = abs(uSize.x*ca) + abs(uSize.y*sa);
    float p = dot((vTex-0.5)*uSize, vec2(ca, sa))/span + 0.5;
    float centre = mix(-uSweepW, 1.+uSweepW, clamp(uSweepT,0.,1.)), half_ = uSweepW*0.5, d = abs(p-centre)/half_;
    float k = d >= 1. ? 0. : pow(1.-sm(clamp(d,0.,1.)), 1.+(1.-uSweepSoft)*2.) * uSweepStrength;
    c = mix(c, uSweepColor, clamp(k*(0.35+0.65*dot(c,LUMA)), 0., 1.));
  }
  oColor = vec4(clamp(c,0.,1.), 1.);
}`;

const GLITCH_FRAG = HEAD + `
uniform sampler2D uTex; uniform vec2 uSize;
uniform float uWobbleAmp, uWobbleFreq, uWobblePhase;
uniform int uNSlices; uniform vec4 uSlices[32];
uniform int uNBlocks; uniform vec4 uBlockDst[24]; uniform vec4 uBlockSrc[24];
uniform int uNBands; uniform vec4 uBands[16]; uniform vec4 uBandOp[16];
uniform vec2 uSplit; uniform vec3 uTint; uniform float uTintA, uNoise, uScan, uScanGap, uFlick, uSeed;
vec3 S(vec2 uv){ uv.x = fract(uv.x); uv.y = clamp(uv.y, 0., 1.); return texture(uTex, uv).rgb; }
void main(){
  vec2 uv = vTex;
  float shift = uWobbleAmp * sin(uv.y*6.28318*uWobbleFreq + uWobblePhase) * (0.4 + 0.6*sin(uv.y*uSize.y*0.013 + uWobblePhase));
  for (int i = 0; i < 32; i++) { if (i >= uNSlices) break; if (uv.y >= uSlices[i].x && uv.y < uSlices[i].y) shift += uSlices[i].z; }
  uv.x -= shift;
  bool inv = false;
  for (int i = 0; i < 24; i++) {
    if (i >= uNBlocks) break;
    vec4 d = uBlockDst[i];
    if (vTex.x >= d.x && vTex.x < d.x + d.z && vTex.y >= d.y && vTex.y < d.y + d.w) { uv = vec2(vTex.x - d.x + uBlockSrc[i].x, vTex.y - d.y + uBlockSrc[i].y); inv = uBlockSrc[i].z > 0.5; }
  }
  vec3 c = vec3(S(uv - uSplit).r, S(uv).g, S(uv + uSplit).b);
  if (inv) c = 1. - c;
  for (int i = 0; i < 16; i++) {
    if (i >= uNBands) break;
    vec4 b = uBands[i];
    if (vTex.y >= b.x && vTex.y < b.y && vTex.x >= b.z && vTex.x < b.w) {
      float op = uBandOp[i].x;
      if (op < 0.5) c = c.gbr; else if (op < 1.5) c = c.brg; else if (op < 2.5) c = 1. - c; else c = floor(c*3. + 0.5)/3.;
    }
  }
  c = mix(c, uTint, uTintA);
  if (uNoise > 0.) { vec2 fc = gl_FragCoord.xy; float n = hash21(fc + uSeed*13.7); if (n < 0.25) c += (hash21(fc*1.7 + uSeed) - 0.5) * uNoise; }
  float line = (uScan > 0. && mod(floor(vTex.y*uSize.y), uScanGap) < 0.5) ? 1. - uScan*0.6 : 1.;
  oColor = vec4(clamp(c*line*uFlick, 0., 1.), 1.);
}`;

const TRANS_FRAG = HEAD + `
uniform sampler2D uA, uB; uniform vec4 uWinA, uWinB; uniform vec2 uSize;
uniform int uType; uniform float uT, uAngle, uSoft, uSeed, uStrips, uMaxBlock, uIntensity; uniform vec2 uDir;
vec3 A(vec2 p){ return texture(uA, uWinA.xy + clamp(p,0.,1.)*uWinA.zw).rgb; }
vec3 B(vec2 p){ return texture(uB, uWinB.xy + clamp(p,0.,1.)*uWinB.zw).rgb; }
void main(){
  vec2 p = vTex; float t = uT; vec3 c;
  if (uType == 0) c = mix(A(p), B(p), t);
  else if (uType == 1) {
    float a = radians(uAngle), ca = cos(a), sa = sin(a), span = abs(uSize.x*ca)+abs(uSize.y*sa), s2 = uSoft*0.5;
    float pp = dot((p-0.5)*uSize, vec2(ca,sa))/span + 0.5, edge = mix(-s2, 1.+s2, t);
    c = mix(A(p), B(p), sm(clamp((edge-pp)/max(0.001,uSoft)+0.5, 0., 1.)));
  }
  else if (uType == 2 || uType == 3) {
    vec2 o = -uDir*(1.-t), q = p - o;
    if (q.x >= 0. && q.x < 1. && q.y >= 0. && q.y < 1.) c = B(q); else c = (uType == 3) ? A(p + uDir*t) : A(p);
  }
  else if (uType == 4) {
    float r = mix(0., length(uSize)*0.5, t), d = length((p-0.5)*uSize), s2 = max(1., min(uSize.x,uSize.y)*uSoft*0.5);
    c = mix(A(p), B(p), sm(clamp((r-d)/s2+0.5, 0., 1.)));
  }
  else if (uType == 5) {
    float f = fract((abs(uDir.y) > 0.5 ? p.y : p.x) * uStrips);
    c = mix(A(p), B(p), clamp((t*1.1 - f*0.85)*10., 0., 1.));
  }
  else if (uType == 6) {
    float s = max(1., floor(1. + min(uSize.x,uSize.y)*uMaxBlock*sin(3.14159*t)*3. + 0.5));
    vec2 q = (floor(p*uSize/s)*s + s*0.5)/uSize;
    c = t < 0.5 ? A(q) : B(q);
  }
  else if (uType == 7) {
    float za = 1.+t*0.6, zb = 1.5-t*0.5;
    c = mix(A((p-0.5)/za+0.5), B((p-0.5)/zb+0.5), sm(t));
  }
  else if (uType == 8) {
    float amp = 0.12*sin(3.14159*t) + 1./uSize.x, la = dot(A(p),LUMA)-0.5, lb = dot(B(p),LUMA)-0.5;
    c = mix(A(vec2(p.x + lb*amp, p.y)), B(vec2(p.x - la*amp, p.y)), sm(t));
  }
  else {
    float rows = max(8., floor(uSize.y/12.+0.5)), band = floor(p.y*rows);
    float th = 0.2 + 0.6*hash11(band + uSeed*977.), env = sin(3.14159*t)*uIntensity;
    float dx = (hash11(band*3.1 + uSeed + floor(t*30.)) - 0.5) * 0.2 * env * 2.;
    float sp = env*0.02;
    vec2 q = vec2(p.x + dx, p.y); bool useB = t > th;
    vec3 r = useB ? B(q - vec2(sp,0.)) : A(q - vec2(sp,0.)), g = useB ? B(q) : A(q), b = useB ? B(q + vec2(sp,0.)) : A(q + vec2(sp,0.));
    c = vec3(r.r, g.g, b.b);
    if (mod(floor(p.y*uSize.y), 3.) < 0.5) c *= 1. - 0.25*env;
  }
  oColor = vec4(clamp(c,0.,1.), 1.);
}`;

const h32 = (a, b) => (Math.imul(a | 0, 73856093) ^ Math.imul(b | 0, 19349663)) >>> 0;
const ri = (r, lo, hi) => lo + Math.floor(r() * (hi - lo + 1));

/** The glitch recipe for one frame: slices, blocks, bands, split, wobble and finishing values (all in 0..1 screen units). */
export function glitchPlan(options = {}, w = 1280, h = 720) {
  const o = { ...glitchDefaults, ...options }, level = clamp(o.intensity, 0, 4) * burstLevel(o);
  const plan = { slices: [], blocks: [], bands: [], active: level > 0, split: [0, 0], wobbleAmp: 0, wobbleFreq: o.wobbleFreq, wobblePhase: 0, tint: parseColor(o.tintColor).map((v) => v / 255), tintA: 0, noise: 0, scan: 0, scanGap: Math.max(2, Math.round(o.scanlineGap)), flick: 1, seed: o.seed + o.frame * 0.37 };
  if (!plan.active) return plan;
  const r = rng(h32(o.seed, Math.floor(o.frame / Math.max(1, o.hold)))), amt = (v) => clamp(v * level, 0, 1), short = Math.min(w, h);
  plan.wobblePhase = r() * Math.PI * 2; plan.wobbleAmp = amt(o.wobble) * 0.02;
  const ns = Math.min(32, Math.round(o.sliceCount * amt(o.slices)));
  for (let i = 0; i < ns; i++) {
    const y0 = r() * h, hh = ri(r, 1, Math.max(2, Math.round(h * 0.06 * (0.3 + amt(o.slices)))));
    plan.slices.push([y0 / h, Math.min(h, y0 + hh) / h, (r() * 2 - 1) * o.sliceShift * (0.4 + 0.6 * amt(o.slices)), 0]);
  }
  const nb = Math.min(24, Math.round(o.blockCount * amt(o.blocks)));
  for (let i = 0; i < nb; i++) {
    const bw = ri(r, 4, Math.max(5, Math.round(short * o.blockSize * (0.4 + 0.6 * amt(o.blocks))) * 2)), bh = ri(r, 3, Math.max(4, Math.round(short * o.blockSize * 0.5)));
    const x = ri(r, 0, Math.max(0, w - bw)), y = ri(r, 0, Math.max(0, h - bh));
    const sx = clamp(x + ri(r, -Math.round(w * 0.2), Math.round(w * 0.2)), 0, Math.max(0, w - bw)), sy = clamp(y + ri(r, -Math.round(h * 0.1), Math.round(h * 0.1)), 0, Math.max(0, h - bh));
    plan.blocks.push({ dst: [x / w, y / h, bw / w, bh / h], src: [sx / w, sy / h, r() < o.invert * level * 2 ? 1 : 0, 0] });
  }
  const swapMode = r() < 0.5 ? 0 : 1;
  const bandOps = [[o.channelSwap, swapMode], [o.invert, 2], [o.posterBands, 3]];
  for (const [prob, op] of bandOps) {
    if (!(prob > 0)) continue;
    const n = Math.round(6 * prob * level);
    for (let i = 0; i < n && plan.bands.length < 16; i++) {
      const y0 = ri(r, 0, h - 1), y1 = Math.min(h, y0 + ri(r, 2, Math.max(3, Math.round(h * 0.08))));
      const x0 = r() < 0.5 ? 0 : ri(r, 0, w >> 1), x1 = r() < 0.5 ? w : ri(r, (w >> 1) + 1, w);
      plan.bands.push({ rect: [y0 / h, y1 / h, x0 / w, x1 / w], op });
    }
  }
  const split = o.rgbSplit > 0 ? amt(o.rgbSplit) * o.rgbSplitMax * w * (1 - o.rgbJitter * 0.7 * r()) : 0, ang = (o.rgbAngle * Math.PI) / 180;
  plan.split = [(Math.cos(ang) * split) / w, (Math.sin(ang) * split) / h];
  plan.tintA = amt(o.tint) * 0.35; plan.noise = amt(o.noise) * 90 / 255; plan.scan = amt(o.scanlines);
  plan.flick = 1 + (r() < clamp(o.flicker * level * 3, 0, 1) ? (r() * 2 - 1) * 0.35 * amt(o.flicker * 3) : 0);
  return plan;
}

export function createGpu(canvas, { width, height } = {}) {
  if (width) canvas.width = width; if (height) canvas.height = height;
  const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, premultipliedAlpha: false, preserveDrawingBuffer: true });
  if (!gl) throw new Error('WebGL2 is not available in this browser/context');
  const compile = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
  const vs = compile(gl.VERTEX_SHADER, VERT), programs = {};
  const program = (name, frag) => {
    if (programs[name]) return programs[name];
    const p = gl.createProgram(); gl.attachShader(p, vs); gl.attachShader(p, compile(gl.FRAGMENT_SHADER, frag)); gl.bindAttribLocation(p, 0, 'aPos'); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const loc = {}; return (programs[name] = { p, u: (n) => (n in loc ? loc[n] : (loc[n] = gl.getUniformLocation(p, n))) });
  };
  const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

  const newTex = (w, h, data = null) => {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, data);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    return t;
  };
  /** Uploads a picture ({width,height,data}, ImageData, <img>, <canvas>, ImageBitmap) and returns a handle for render()/transition(). */
  function createTexture(src) {
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    let width, height;
    if (src.data && src.width) { width = src.width; height = src.height; gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, width, height, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(src.data.buffer, src.data.byteOffset, src.data.byteLength)); }
    else { width = src.naturalWidth || src.videoWidth || src.width; height = src.naturalHeight || src.videoHeight || src.height; gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); }
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    return { tex: t, width, height };
  }
  const targets = []; // ping-pong render targets sized to the canvas
  const target = (i) => {
    const W = canvas.width, H = canvas.height;
    if (!targets[i] || targets[i].w !== W || targets[i].h !== H) {
      if (targets[i]) { gl.deleteTexture(targets[i].tex); gl.deleteFramebuffer(targets[i].fb); }
      const tex = newTex(W, H), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
      targets[i] = { tex, fb, w: W, h: H };
    }
    return targets[i];
  };
  const bindTex = (unit, tex) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tex); };
  const draw = (fb) => { gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, canvas.width, canvas.height); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
  const coverWindow = (img, view = {}) => {                                                      // uv window (x0,y0,w,h) that cover-fits `img` into the canvas at a given zoom/centre
    const ia = img.width / img.height, ca = canvas.width / canvas.height, z = Math.max(1, view.zoom || 1);
    let bw = 1, bh = 1; if (ia > ca) bw = ca / ia; else bh = ia / ca;
    const ww = bw / z, wh = bh / z, cx = view.x ?? 0.5, cy = view.y ?? 0.5;
    return [clamp(cx - ww / 2, 0, 1 - ww), clamp(cy - wh / 2, 0, 1 - wh), ww, wh];
  };
  const set1 = (P, n, v) => gl.uniform1f(P.u(n), v), set3 = (P, n, c) => gl.uniform3f(P.u(n), c[0], c[1], c[2]);

  /**
   * Draws one frame. options: { image (handle), view: {x,y,zoom}, tone: { saturation, contrast, brightness, sepia, bw, duotone:{shadow,highlight,contrast},
   * vignette:{strength,radius,softness,color} }, sweep: {t,angle,width,strength,color,softness}, glitch: glitch.js options (+frame) }
   */
  function render({ image, view, tone = {}, sweep = null, glitch = null }) {
    const W = canvas.width, H = canvas.height, P = program('base', BASE_FRAG), win = coverWindow(image, view);
    gl.useProgram(P.p); bindTex(0, image.tex); gl.uniform1i(P.u('uTex'), 0);
    gl.uniform4f(P.u('uWin'), win[0], win[1], win[2], win[3]); gl.uniform2f(P.u('uSize'), W, H);
    set1(P, 'uSat', tone.saturation ?? 1); set1(P, 'uContrast', tone.contrast ?? 1); set1(P, 'uBright', (tone.brightness ?? 0) / 255);
    set1(P, 'uSepia', tone.sepia ?? 0); set1(P, 'uBw', tone.bw ?? 0);
    const d = tone.duotone; set1(P, 'uDuo', d ? 1 : 0); set1(P, 'uDuoContrast', d?.contrast ?? 1.1);
    set3(P, 'uDuoA', (d ? parseColor(d.shadow ?? '#14213d') : [0, 0, 0]).map((v) => v / 255)); set3(P, 'uDuoB', (d ? parseColor(d.highlight ?? '#fca311') : [0, 0, 0]).map((v) => v / 255));
    const v = tone.vignette; set1(P, 'uVigStrength', v ? (v.strength ?? 0.6) : 0); set1(P, 'uVigRadius', v?.radius ?? 0.75); set1(P, 'uVigSoft', v?.softness ?? 0.55); set3(P, 'uVigColor', parseColor(v?.color ?? '#000000').map((x) => x / 255));
    set1(P, 'uSweepOn', sweep ? 1 : 0); set1(P, 'uSweepT', sweep?.t ?? 0); set1(P, 'uSweepAngle', sweep?.angle ?? 25); set1(P, 'uSweepW', sweep?.width ?? 0.22); set1(P, 'uSweepStrength', sweep?.strength ?? 0.55); set1(P, 'uSweepSoft', sweep?.softness ?? 0.6); set3(P, 'uSweepColor', parseColor(sweep?.color ?? '#ffffff').map((x) => x / 255));
    const plan = glitch ? glitchPlan(glitch, W, H) : null, useGlitch = plan && plan.active;
    draw(useGlitch ? target(0).fb : null);
    if (!useGlitch) return;
    const G = program('glitch', GLITCH_FRAG);
    gl.useProgram(G.p); bindTex(0, target(0).tex); gl.uniform1i(G.u('uTex'), 0); gl.uniform2f(G.u('uSize'), W, H);
    set1(G, 'uWobbleAmp', plan.wobbleAmp); set1(G, 'uWobbleFreq', plan.wobbleFreq); set1(G, 'uWobblePhase', plan.wobblePhase);
    const pack = (list, per) => { const a = new Float32Array(per * 4); list.forEach((v, i) => a.set(v, i * 4)); return a; };
    gl.uniform1i(G.u('uNSlices'), plan.slices.length); if (plan.slices.length) gl.uniform4fv(G.u('uSlices[0]'), pack(plan.slices, plan.slices.length));
    gl.uniform1i(G.u('uNBlocks'), plan.blocks.length); if (plan.blocks.length) { gl.uniform4fv(G.u('uBlockDst[0]'), pack(plan.blocks.map((b) => b.dst), plan.blocks.length)); gl.uniform4fv(G.u('uBlockSrc[0]'), pack(plan.blocks.map((b) => b.src), plan.blocks.length)); }
    gl.uniform1i(G.u('uNBands'), plan.bands.length); if (plan.bands.length) { gl.uniform4fv(G.u('uBands[0]'), pack(plan.bands.map((b) => b.rect), plan.bands.length)); gl.uniform4fv(G.u('uBandOp[0]'), pack(plan.bands.map((b) => [b.op, 0, 0, 0]), plan.bands.length)); }
    gl.uniform2f(G.u('uSplit'), plan.split[0], plan.split[1]); set3(G, 'uTint', plan.tint); set1(G, 'uTintA', plan.tintA); set1(G, 'uNoise', plan.noise); set1(G, 'uScan', plan.scan); set1(G, 'uScanGap', plan.scanGap); set1(G, 'uFlick', plan.flick); set1(G, 'uSeed', plan.seed);
    draw(null);
  }

  /** Draws the transition from picture a to picture b (handles) at progress t. Types: gpuTransitions. */
  function transition(a, b, t, { type = 'dissolve', ease: e = 'inOut', angle = 0, direction = 'left', softness = 0.15, seed = 1, intensity = 1, strips = 8, maxBlock = 0.06 } = {}) {
    const ti = gpuTransitions.indexOf(type); if (ti < 0) throw new Error(`GPU transition "${type}" unavailable. Use ${gpuTransitions.join(', ')} (pixelsort is CPU only)`);
    const W = canvas.width, H = canvas.height, P = program('trans', TRANS_FRAG), te = (typeof e === 'function' ? e : ease[e] || ease.inOut)(clamp(t, 0, 1));
    gl.useProgram(P.p); bindTex(0, a.tex); bindTex(1, b.tex); gl.uniform1i(P.u('uA'), 0); gl.uniform1i(P.u('uB'), 1);
    const wa = coverWindow(a), wb = coverWindow(b); gl.uniform4f(P.u('uWinA'), wa[0], wa[1], wa[2], wa[3]); gl.uniform4f(P.u('uWinB'), wb[0], wb[1], wb[2], wb[3]);
    gl.uniform2f(P.u('uSize'), W, H); gl.uniform1i(P.u('uType'), ti); set1(P, 'uT', te); set1(P, 'uAngle', angle); set1(P, 'uSoft', softness); set1(P, 'uSeed', seed); set1(P, 'uStrips', strips); set1(P, 'uMaxBlock', maxBlock); set1(P, 'uIntensity', intensity);
    gl.uniform2f(P.u('uDir'), direction === 'left' ? -1 : direction === 'right' ? 1 : 0, direction === 'up' ? -1 : direction === 'down' ? 1 : 0);
    draw(null);
  }

  /** Reads the canvas back as { width, height, data } (top row first), e.g. to compare with CPU output or export a frame. */
  function readPixels() {
    const W = canvas.width, H = canvas.height, raw = new Uint8Array(W * H * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, raw);
    const out = new Uint8ClampedArray(W * H * 4); for (let y = 0; y < H; y++) out.set(raw.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
    return { width: W, height: H, data: out };
  }
  function deleteTexture(h) { gl.deleteTexture(h.tex); }
  function dispose() { for (const t of targets) if (t) { gl.deleteTexture(t.tex); gl.deleteFramebuffer(t.fb); } for (const k in programs) gl.deleteProgram(programs[k].p); }
  return { gl, canvas, createTexture, deleteTexture, render, transition, readPixels, dispose };
}
