// Runs the GPU + worker checks (gpu-demo.html) in headless Chromium. Needs Playwright:  npm i -D playwright
// Usage: node test/browser.mjs [--shots dir]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
let chromium;
try { chromium = createRequire(import.meta.url)('playwright').chromium; } catch { console.error('Playwright is not installed (npm i -D playwright). Skipping browser tests.'); process.exit(0); }

const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.jpg': 'image/jpeg', '.png': 'image/png', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  const file = path.join(repo, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!file.startsWith(repo) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(file)] || 'application/octet-stream' }); fs.createReadStream(file).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
const imgs = ['assets/greek/08_roman_greece/sculpture/met_248475_Marble_head_of_Epikouros.jpg', 'assets/greek/05_archaic/vases/met_247252_Terracotta_neck_amphora_jar.jpg'].map((p) => '../' + p).join('|');

const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1500, height: 900 } });
page.on('pageerror', (e) => console.error('pageerror:', e.message));
await page.goto(`http://127.0.0.1:${port}/filters/gpu-demo.html?img=${encodeURIComponent(imgs)}`);
await page.waitForFunction('window.__done', null, { timeout: 280000 }).catch(() => console.error('timed out waiting for the page'));
const results = await page.evaluate('window.__results || null');
if (process.argv.includes('--shots')) await page.screenshot({ path: path.join(process.argv[process.argv.indexOf('--shots') + 1], 'gpu-demo.png'), fullPage: true });
await browser.close(); server.close();

if (!results) { console.error('FAIL: no results'); process.exit(1); }
for (const c of results.checks) console.log(`${c.ok ? 'ok  ' : 'FAIL'} ${c.name}: ${c.value} (limit ${c.max})`);
console.log('timings (ms/frame at 1280x720):', JSON.stringify(results.timingMs));
process.exit(results.pass && results.available ? 0 : 1);
