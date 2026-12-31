// Runs all Node tests side by side and prints each part's output when it finishes. Exits with 1 if any part fails.
import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), SHARDS = 4;
const parts = [['smoke.mjs'], ['modules.mjs'], ['templates.mjs'], ['text.mjs'], ...Array.from({ length: SHARDS }, (_, i) => ['catalog.mjs', `${i}/${SHARDS}`])];
const results = await Promise.all(parts.map(([file, ...args]) => new Promise((done) => {
  let out = ''; const p = spawn(process.execPath, [path.join(here, file), ...args]); p.stdout.on('data', (d) => { out += d; }); p.stderr.on('data', (d) => { out += d; });
  p.on('close', (code) => { const label = [file, ...args].join(' '); console.log(`--- ${label}${code ? ' FAILED' : ''}\n${out.trimEnd()}`); done([label, code]); });
})));
const failed = results.filter(([, code]) => code).map(([label]) => label);
console.log(failed.length ? `\nFAILED: ${failed.join(', ')}` : `\nAll ${parts.length} test parts passed`);
process.exit(failed.length ? 1 : 0);
