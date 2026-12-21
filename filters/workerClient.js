// A small pool of module workers so heavy filters (oil paint, parchment, halftone, glitch frames, ...) never block the UI.
//
//   const pool = createFilterPool({ size: 3 });
//   const out  = await pool.apply('parchment', imageData, { burn: 0.7 });
//   const out2 = await pool.preset('heritage-parchment', imageData);
//   const lay  = await pool.loginLayout(imageData, { width: 1920, height: 1080 });
//   pool.close();
//
// Images are copied to the worker by default; pass { transfer: true } to move the buffer instead (faster, but the
// original ImageData becomes unusable). Results come back as { width, height, data }.
export function createFilterPool({ size = 0, url = new URL('./worker.js', import.meta.url) } = {}) {
  const n = Math.max(1, size || Math.min(4, (typeof navigator !== 'undefined' && navigator.hardwareConcurrency) ? navigator.hardwareConcurrency - 1 : 2));
  const workers = [], idle = [], queue = [], pending = new Map(); let nextId = 1, closed = false;
  const plain = (img, transfer) => ({ width: img.width, height: img.height, data: transfer ? img.data : new Uint8ClampedArray(img.data) });

  const pump = () => {
    while (idle.length && queue.length) {
      const w = idle.pop(), job = queue.shift();
      pending.set(job.id, { ...job, worker: w });
      w.postMessage({ id: job.id, op: job.op, ...job.args }, job.transfer);
    }
  };
  for (let i = 0; i < n; i++) {
    const w = new Worker(url, { type: 'module' });
    w.onmessage = (e) => {
      const { id, result, error } = e.data, job = pending.get(id); pending.delete(id);
      if (job) { idle.push(job.worker); error ? job.reject(new Error(error)) : job.resolve(result); }
      pump();
    };
    w.onerror = (e) => { for (const [id, job] of pending) if (job.worker === w) { pending.delete(id); job.reject(new Error(e.message || 'worker error')); } };
    workers.push(w); idle.push(w);
  }
  const run = (op, args, transfers, transfer) => {
    if (closed) return Promise.reject(new Error('pool is closed'));
    return new Promise((resolve, reject) => { queue.push({ id: nextId++, op, args, transfer: transfers, resolve, reject }); pump(); });
  };
  const withImage = (op, key, img, rest, transfer) => { const p = plain(img, transfer); return run(op, { [key]: p, ...rest }, [p.data.buffer]); };
  return {
    size: n,
    apply: (name, image, options = {}, { transfer = false } = {}) => withImage('filter', 'image', image, { name, options }, transfer),
    preset: (id, image, ctx = {}, { transfer = false } = {}) => withImage('preset', 'image', image, { presetId: id, ctx }, transfer),
    loginLayout: (image, options = {}, { transfer = false } = {}) => withImage('loginLayout', 'image', image, { options }, transfer),
    transition: (a, b, t, options = {}) => { const pa = plain(a), pb = plain(b); return run('transition', { a: pa, b: pb, t, options }, [pa.data.buffer, pb.data.buffer]); },
    close() { closed = true; workers.forEach((w) => w.terminate()); },
  };
}
