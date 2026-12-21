// Web Worker entry: runs CPU filters off the main thread. Use through workerClient.js.
import { applyFilter, applyPreset } from './index.js';
import { transition } from './motion.js';
import { loginLayout } from './layout.js';

const ops = {
  filter: ({ name, image, options }) => applyFilter(name, image, options),
  preset: ({ presetId, image, ctx }) => applyPreset(presetId, image, ctx),
  transition: ({ a, b, t, options }) => transition(a, b, t, options),
  loginLayout: ({ image, options }) => { const r = loginLayout(image, options); return { ...r }; },
};

self.onmessage = (e) => {
  const { id, op, ...args } = e.data;
  try {
    const result = ops[op](args), img = result.image && result.image.data ? result.image : result;
    self.postMessage({ id, result }, [img.data.buffer]);
  } catch (err) { self.postMessage({ id, error: String(err && err.message || err) }); }
};
