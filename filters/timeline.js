// Sequencer: turns a list of scenes (image + motion + effects + transition) into frames.
// const tl = createTimeline({ width: 1280, height: 720, fps: 30, scenes: [...] });
// for (const frame of tl.frames()) draw(frame);   // or tl.renderFrame(42)
import { clamp } from './utils.js';
import { fitCover } from './layout.js';
import { kenBurns, createParallax, motionEffect, loopEffects, transition } from './motion.js';
import { applyFilter } from './index.js';

/**
 * scene = {
 *   image,                                  // { width, height, data }
 *   duration: 4,                            // seconds on screen (including any overlap with neighbours)
 *   motion: { type: 'kenBurns'|'parallax'|'none', ...options },       // camera move over the scene
 *   bake: [ 'sepia', { name: 'vignette', options: {...} } ],        // filters applied ONCE to the picture (fast)
 *   fx:   [ { name: 'glitch', options: {...} }, { type: 'lightSweep', period: 2, ... } ],  // applied every frame
 *   transition: { type: 'dissolve', duration: 0.8, ...options },    // into the NEXT scene; the two scenes overlap for `duration`
 * }
 */
export function createTimeline({ width = 1280, height = 720, fps = 30, scenes = [], headroom = 1.3 } = {}) {
  if (!scenes.length) throw new Error('createTimeline needs at least one scene');
  const starts = [], ends = [];
  scenes.forEach((s, i) => {
    const start = i === 0 ? 0 : ends[i - 1] - (scenes[i - 1].transition?.duration || 0);
    starts.push(start); ends.push(start + s.duration);
  });
  const total = ends[ends.length - 1], frameCount = Math.max(1, Math.round(total * fps)), prepared = new Map();

  const toChain = (list = []) => list.map((s) => (typeof s === 'string' ? { name: s } : s));
  const prep = (i) => {
    if (prepared.has(i)) return prepared.get(i);
    const sc = scenes[i], mt = sc.motion?.type || 'kenBurns', P = { motion: mt };
    if (mt === 'parallax') P.parallax = createParallax(sc.image, { width, height, ...sc.motion });
    else {
      const k = mt === 'kenBurns' ? headroom : 1;
      let base = fitCover(sc.image, Math.round(width * k), Math.round(height * k));
      for (const step of toChain(sc.bake)) base = applyFilter(step.name, base, step.options);
      P.base = base;
    }
    if (mt === 'parallax' && sc.bake?.length) P.bake = toChain(sc.bake);
    prepared.set(i, P);
    return P;
  };

  /** Renders scene i at local time `sec`. `frame` is the global frame number (drives glitch etc.). */
  const sceneFrame = (i, sec, frame) => {
    const sc = scenes[i], P = prep(i), u = clamp(sec / sc.duration, 0, 1);
    let img;
    if (P.motion === 'parallax') { img = P.parallax.render(u); for (const s of P.bake || []) img = applyFilter(s.name, img, s.options); }
    else if (P.motion === 'kenBurns') img = kenBurns(P.base, { t: u, width, height, ...sc.motion });
    else img = fitCover(P.base, width, height);
    for (const fx of sc.fx || []) {
      if (fx.name) img = applyFilter(fx.name, img, { ...fx.options, frame });
      else if (fx.type && loopEffects[fx.type]) { const { type, period, ...o } = fx; img = motionEffect(type, img, { ...o, t: ((sec / (period || sc.duration)) % 1 + 1) % 1 }); }
      else throw new Error(`Unknown fx ${JSON.stringify(fx)}`);
    }
    return img;
  };

  const renderFrame = (n) => {
    n = clamp(Math.round(n), 0, frameCount - 1);
    const time = Math.min(n / fps, total - 1e-6);
    let i = scenes.length - 1; while (i > 0 && time < starts[i]) i--;                 // latest scene that has started
    const cur = i > 0 && time < starts[i] + (scenes[i - 1].transition?.duration || 0) ? i - 1 : i;   // inside the overlap, scene i-1 is still "a"
    const nextI = cur + 1, tr = scenes[cur].transition;
    if (tr && tr.duration > 0 && nextI < scenes.length && time >= starts[nextI]) {
      const { type, duration, ...opts } = tr, p = (time - starts[nextI]) / duration;
      return transition(sceneFrame(cur, time - starts[cur], n), sceneFrame(nextI, time - starts[nextI], n), p, { type, frame: n, ...opts });
    }
    return sceneFrame(cur, time - starts[cur], n);
  };

  return {
    width, height, fps, frameCount, duration: total, starts, ends,
    renderFrame,
    /** Generator over frames [from, to). */
    *frames(from = 0, to = frameCount, step = 1) { for (let n = from; n < to; n += step) yield renderFrame(n); },
    /** Which scene index is on screen at frame n (the outgoing one during a transition). */
    sceneAt(n) { const t = n / fps; let i = scenes.length - 1; while (i > 0 && t < starts[i]) i--; return i; },
  };
}
