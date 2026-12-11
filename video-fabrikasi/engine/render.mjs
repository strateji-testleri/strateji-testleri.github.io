// Node tarafı: timeline.json -> kareleri paralel render et -> mp4 (sessiz) + cues.json
// Kullanım: node engine/render.mjs <timeline.json> <out_dir> [--workers 4] [--preview]
import { chromium } from 'playwright';
import http from 'http';
import fs from 'fs';
import path from 'path';
import { spawn } from 'child_process';
import { fileURLToPath } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const tlPath = args[0], outDir = args[1];
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const WORKERS = parseInt(opt('--workers', '4'));
const ONLY = opt('--frames', null); // "a:b" test amaçlı
const STILLS = opt('--stills', null); // "1.0,5.2" -> png kareler
const tl = JSON.parse(fs.readFileSync(tlPath, 'utf8'));
fs.mkdirSync(outDir, { recursive: true });

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.otf': 'font/otf', '.ttf': 'font/ttf' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const url = `http://127.0.0.1:${server.address().port}/engine/index.html`;

// Her işçi kendi tarayıcısını açar: yazılımsal GPU (SwiftShader) süreci tarayıcı başına tektir,
// ayrı tarayıcılar CPU çekirdeklerini paralel kullanır.
const browsers = [];
async function openPage() {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-sandbox'] });
  browsers.push(browser);
  const page = await browser.newPage({ viewport: { width: 540, height: 960 } });
  page.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
  page.on('pageerror', e => console.error('[pageerror]', e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.FACTORY_READY === true);
  const info = await page.evaluate(async (tl) => await window.FACTORY.init(tl), tl);
  return { page, info };
}

const fps = tl.fps, total = Math.round(tl.duration * fps);
const t0 = Date.now();

if (STILLS) {
  const { page } = await openPage();
  for (const s of STILLS.split(',')) {
    const data = await page.evaluate((t) => window.FACTORY.render(t, 0.95), parseFloat(s));
    fs.writeFileSync(path.join(outDir, `still_${s}.jpg`), Buffer.from(data.split(',')[1], 'base64'));
  }
  console.log('stills done', (Date.now() - t0) / 1000, 's');
  await Promise.all(browsers.map(b => b.close())); server.close(); process.exit(0);
}

let [fa, fb] = ONLY ? ONLY.split(':').map(Number) : [0, total];
const n = fb - fa;
const chunk = Math.ceil(n / WORKERS);
let done = 0;
const segs = [];
async function worker(w) {
  const a = fa + w * chunk, b = Math.min(fb, a + chunk);
  if (a >= b) return;
  const { page, info } = await openPage();
  if (w === 0) fs.writeFileSync(path.join(outDir, 'cues.json'), JSON.stringify(info.cues, null, 1));
  const seg = path.join(outDir, `seg_${String(w).padStart(2, '0')}.mp4`);
  segs[w] = seg;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', String(fps), seg], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = a; f < b; f++) {
    const data = await page.evaluate(([t]) => window.FACTORY.render(t, 0.94), [f / fps]);
    const buf = Buffer.from(data.split(',')[1], 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    done++;
    if (done % 30 === 0) {
      const el = (Date.now() - t0) / 1000;
      process.stdout.write(`\r  kare ${done}/${n}  ${(done / el).toFixed(2)} fps  kalan ~${((n - done) / (done / el)).toFixed(0)} sn   `);
    }
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await page.close();
}
await Promise.all([...Array(WORKERS).keys()].map(worker));
const list = path.join(outDir, 'segs.txt');
fs.writeFileSync(list, segs.filter(Boolean).map(s => `file '${path.resolve(s)}'`).join('\n'));
await new Promise((res, rej) => {
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', path.join(outDir, 'video_silent.mp4')], { stdio: 'inherit' });
  ff.on('close', c => c === 0 ? res() : rej(new Error('concat failed')));
});
segs.filter(Boolean).forEach(s => fs.unlinkSync(s)); fs.unlinkSync(list);
console.log(`\nrender tamam: ${n} kare, ${((Date.now() - t0) / 1000).toFixed(0)} sn`);
await Promise.all(browsers.map(b => b.close())); server.close();
