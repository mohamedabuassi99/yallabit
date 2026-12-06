import puppeteer from 'puppeteer-core';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, existsSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve, basename } from 'node:path';
import { findChrome } from './chrome.mjs';
// node render.mjs scene.html <dur> out.mp4 video           → the video (silent; add sound with synth.mjs)
// node render.mjs scene.html <dur> x.mp4 still 2.5 8 [--grid] → stills/scene-t2.5.jpg … (--grid = screen coordinates over every phone)
// node render.mjs post post.html [out.jpg]                 → one 1080×1350 post (JPEG q95; PNG came out blank on some backgrounds)
// node render.mjs measure assets/app/x.png                 → stills/x-grid.png: the screenshot at screen size (704 wide) with a 50 px grid
const args = process.argv.slice(2);
const GRID = args.includes('--grid'); const A = args.filter(a => a !== '--grid');
mkdirSync('stills', { recursive: true });
const exe = findChrome(); if (!exe) { console.error('✖ Chrome/Chromium/Edge not found. Install Chrome or set CHROME=/path/to/chrome'); process.exit(1); }
const b = await puppeteer.launch({ executablePath: exe, headless: 'new', args: ['--allow-file-access-from-files', '--force-color-profile=srgb'] });
const p = await b.newPage();
const ready = () => p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); });
const seek = t => p.evaluate(ms => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms; } }, t * 1000);

if (A[0] === 'measure') {
  const img = resolve(A[1] || ''); if (!existsSync(img)) { console.error('usage: node render.mjs measure assets/app/x.png'); process.exit(2); }
  const tmp = resolve('stills/.measure.html');
  writeFileSync(tmp, `<!doctype html><html><head><link rel="stylesheet" href="${pathToFileURL(resolve('common.css')).href}"><style>html,body{height:auto;width:704px;background:#fff}.screen{border-radius:0;height:auto;min-height:1526px}</style></head>
<body><div class="screen"><img src="${pathToFileURL(img).href}" style="width:704px;display:block"></div>
<script src="${pathToFileURL(resolve('common.js')).href}"></script></body></html>`);
  await p.setViewport({ width: 704, height: 1526, deviceScaleFactor: 1 });
  await p.goto(pathToFileURL(tmp).href + '?grid', { waitUntil: 'load' }); await ready();
  const out = `stills/${basename(img).replace(/\.\w+$/, '')}-grid.png`;
  await p.screenshot({ path: out, fullPage: true });
  console.log('wrote', out, '— numbers are screen px (704×1526). Put .hl/.tap at these values.');
} else if (A[0] === 'post') {
  const SCENE = A[1] || 'post.html', OUT = A[2] || `stills/${basename(SCENE).replace('.html', '')}.jpg`;
  await p.setViewport({ width: 1080, height: 1350, deviceScaleFactor: 1 });
  await p.goto(pathToFileURL(SCENE).href + (GRID ? '?grid' : ''), { waitUntil: 'load' }); await ready();
  await p.evaluate(() => { for (const a of document.getAnimations()) a.finish?.(); });
  await p.screenshot({ path: OUT, type: 'jpeg', quality: 95 });
  console.log('wrote', OUT);
} else {
  const [SCENE = 'scene.html', D = '48', OUT = 'video.mp4', mode = 'video', ...times] = A;
  const FPS = 30, DUR = +D;
  await p.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  await p.goto(pathToFileURL(SCENE).href + (GRID ? '?grid' : ''), { waitUntil: 'load' }); await ready();
  if (mode === 'still') {
    for (const t of times) { await seek(+t); await p.screenshot({ path: `stills/${basename(SCENE).replace('.html', '')}-t${t}.jpg`, type: 'jpeg', quality: 80 }); }
  } else {
    if (GRID) console.log('⚠ --grid is on: this video is for measuring only');
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium', '-r', String(FPS), OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = 0; f < FPS * DUR; f++) {
      await seek(f / FPS);
      const buf = await p.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 150 === 0) console.log('frame', f);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
}
await b.close();
