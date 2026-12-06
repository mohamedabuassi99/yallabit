// node lint.mjs scene.html [screens/*.html …]   — static checks, exit 1 on errors
//   emojis, "128 ر.س"-style money, leftover *asterisks*, missing icons.js, banned screenshots (assets/app/.exclude),
//   animations that show their first frame before their start time (fill-mode both/backwards on a visible first keyframe).
// node lint.mjs --overlap scene.html <dur>       — opens the scene, checks every 0.2 s for captions, stickers, slam words,
//   characters, notifications and the phone screen covering each other or running off the page.
// node lint.mjs --overlap post.html              — same for a still post (<body class="post">), plus big empty areas.
import { readFileSync, existsSync } from 'node:fs';
import { dirname, join, basename } from 'node:path';

const argv = process.argv.slice(2);
if (argv[0] === '--overlap') { await overlap(argv[1], argv[2]); process.exit(0); }
const files = argv;
if (!files.length) { console.log('usage: node lint.mjs scene.html [screens/*.html …]  |  node lint.mjs --overlap scene.html <dur>'); process.exit(2); }

const EMOJI = /(?:\p{Extended_Pictographic}|\p{Regional_Indicator})/u;
const OK_GLYPHS = new Set(['★', '☆', '•', '©', '®', '™', '↗', '←', '→', '↑', '↓']);
const MONEY = /\d[\d,.٬٫]*\s*(?:ر\.?\s?س|ريال|SAR|SR|د\.?إ|AED|درهم|د\.?ك|KWD|ر\.?ق|QAR|USD|\$|€|£)|(?:SAR|SR|AED|USD|\$|€|£)\s*\d/;
let errors = 0, warns = 0;
const err = (f, n, m, l = '') => { errors++; console.log(`✖ ${f}:${n}  ${m}` + (l ? `\n    ${l.trim().slice(0, 140)}` : '')); };
const warn = (f, n, m, l = '') => { warns++; console.log(`⚠ ${f}:${n}  ${m}` + (l ? `\n    ${l.trim().slice(0, 140)}` : '')); };

// keyframes whose first frame is visible (opacity > 0 or a background) — those must not fill backwards before their delay
const visibleStart = new Set();
const scanKeyframes = css => {
  for (const m of css.matchAll(/@keyframes\s+([\w-]+)\s*\{\s*((?:from|0%)[^{]*)\{([^}]*)\}/g)) {
    const op = m[3].match(/opacity\s*:\s*([\d.]+)/);
    if ((op && +op[1] > 0) || /background/.test(m[3])) visibleStart.add(m[1]);
  }
};
for (const css of ['common.css', ...files.map(f => join(dirname(f), 'common.css'))]) if (existsSync(css)) scanKeyframes(readFileSync(css, 'utf8'));

for (const f of files) {
  const src = readFileSync(f, 'utf8');
  scanKeyframes(src);
  const lines = src.split('\n');
  let inStyle = false, inScript = false;
  lines.forEach((l, i) => {
    const n = i + 1;
    if (/<style/.test(l)) inStyle = true;
    if (/<script/.test(l)) inScript = true;
    const text = inStyle || inScript ? '' : l.replace(/<[^>]+>/g, ' ');
    if (/<\/style>/.test(l)) inStyle = false;
    if (/<\/script>/.test(l)) inScript = false;
    for (const ch of text.match(new RegExp(EMOJI, 'gu')) || [])
      if (!OK_GLYPHS.has(ch)) { err(f, n, `emoji "${ch}" — use <i data-i="…"></i> (icons.js) or drop it`, l); break; }
    const noMoney = l.replace(/<span class="money"[^>]*>[^<]*<\/span>/g, '');
    if (!inStyle && !inScript && MONEY.test(noMoney.replace(/<[^>]+>/g, ' ')))
      err(f, n, 'money as plain text — use <span class="money" data-cur="SAR">128</span>', l);
    if (/class="cap"/.test(l) && /\*[^\s*<]+\*/.test(l)) err(f, n, 'caption has *word* — only a leading * marks the accent word', l);
    // fill-mode: "animation: flashA .35s 2.6s both" shows flashA's first frame from t=0
    for (const decl of l.matchAll(/animation\s*:\s*([^;}"]+)/g))
      for (const part of decl[1].split(',')) {
        const tok = part.trim().split(/\s+/), times = tok.filter(x => /^-?[\d.]+m?s$/.test(x));
        const name = tok.find(x => visibleStart.has(x));
        if (name && times.length > 1 && parseFloat(times[1]) > 0 && /\b(both|backwards)\b/.test(part))
          err(f, n, `"${name}" starts visible but fills backwards — use forwards, or it shows before ${times[1]}`, l);
      }
  });
  if (/data-i=|class="money"/.test(src) && !/icons\.js/.test(src)) { errors++; console.log(`✖ ${f}  uses icons/money but doesn't load icons.js (add <script src="icons.js"> before common.js)`); }
  if (/class="st [^"]*"[^>]*>[^<]{0,3}<\/div>/.test(src)) warn(f, 0, 'empty sticker');
  // screenshots that show something the brand must not say (fees, commission, real names…) are listed in assets/app/.exclude
  const ex = join(dirname(f), 'assets/app/.exclude');
  if (existsSync(ex)) for (const bad of readFileSync(ex, 'utf8').split('\n').map(s => s.replace(/#.*/, '').trim()).filter(Boolean))
    lines.forEach((l, i) => { if (l.includes('assets/app/' + bad)) err(f, i + 1, `uses ${bad}, which is in assets/app/.exclude`, l); });
  // voice lines must be present in captions? no — but warn when there is voice and no captions
  if (/class="vo"/.test(src) && !/class="cap"/.test(src)) warn(f, 0, 'voice-over without captions — most people watch muted; add .cap lines');
}
console.log(errors || warns ? `\n${errors} error(s), ${warns} warning(s)` : '✓ lint clean');
process.exit(errors ? 1 : 0);

async function overlap(scene, dur) {
  if (!scene) { console.log('usage: node lint.mjs --overlap scene.html <dur>'); process.exit(2); }
  const { default: puppeteer } = await import('puppeteer-core');
  const { findChrome } = await import('./chrome.mjs');
  const { pathToFileURL } = await import('node:url');
  const src = readFileSync(scene, 'utf8');
  const isPost = /<body[^>]*class="[^"]*\bpost\b/.test(src);
  const H = isPost ? 1350 : 1920;
  const b = await puppeteer.launch({ executablePath: findChrome(), headless: 'new', args: ['--allow-file-access-from-files'] });
  const p = await b.newPage();
  await p.setViewport({ width: 1080, height: H });
  await p.goto(pathToFileURL(scene).href, { waitUntil: 'load' });
  await p.evaluate(async () => { await document.fonts.ready; });
  const times = [];
  if (isPost || !dur) times.push(-1); else for (let t = 0; t <= +dur + 1e-6; t += 0.2) times.push(+t.toFixed(2));
  const hits = new Map(); let bad = 0;
  for (const t of times) {
    const found = await p.evaluate((t, H) => {
      const anims = document.getAnimations();
      if (t < 0) anims.forEach(a => a.finish?.()); else anims.forEach(a => { a.pause(); a.currentTime = t * 1000; });
      const eff = el => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o; };
      const U = rs => rs.reduce((a, r) => a ? { left: Math.min(a.left, r.left), top: Math.min(a.top, r.top), right: Math.max(a.right, r.right), bottom: Math.max(a.bottom, r.bottom) } : { left: r.left, top: r.top, right: r.right, bottom: r.bottom }, null);
      const name = e => '.' + [...e.classList].slice(0, 2).join('.') + (e.id ? '#' + e.id : '') + (e.textContent.trim() ? ` «${e.textContent.trim().replace(/\s+/g, ' ').slice(0, 24)}»` : '');
      const items = [];
      for (const e of document.querySelectorAll('.cap,.st,.sw,.notif,.guy,.screen,.track,.endc .cta,.endc .line,.card,.headline')) {
        let r;
        if (e.matches('.cap')) { const sp = [...e.querySelectorAll('span')].filter(s => eff(s) > .5); if (!sp.length) continue; r = U(sp.map(s => s.getBoundingClientRect())); }
        else { if (eff(e) <= .5) continue; const rs = [e.getBoundingClientRect(), ...[...e.querySelectorAll('.bub')].map(x => x.getBoundingClientRect())]; r = U(rs); }
        if (r.right - r.left < 2 || r.bottom - r.top < 2) continue;
        items.push({ e, r, n: name(e) });
      }
      const out = [];
      for (const a of items) {
        if (!a.e.matches('.screen,.card') && (a.r.left < -4 || a.r.right > 1084 || a.r.top < -4 || a.r.bottom > H + 4)) out.push(`${a.n} runs off the page`);
      }
      for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
        const a = items[i], c = items[j];
        if (a.e.contains(c.e) || c.e.contains(a.e)) continue;
        const w = Math.min(a.r.right, c.r.right) - Math.max(a.r.left, c.r.left), h = Math.min(a.r.bottom, c.r.bottom) - Math.max(a.r.top, c.r.top);
        if (w > 6 && h > 6) out.push(`${a.n} overlaps ${c.n}`);
      }
      // posts: biggest empty rectangle (no text, image, icon or sticker) as a share of the post
      let empty = 0;
      if (t < 0) {
        const C = 54, cols = 20, rows = Math.ceil(H / C), g = Array.from({ length: rows }, () => new Array(cols).fill(0));
        const mark = r => { for (let y = Math.max(0, Math.floor(r.top / C)); y < Math.min(rows, Math.ceil(r.bottom / C)); y++) for (let x = Math.max(0, Math.floor(r.left / C)); x < Math.min(cols, Math.ceil(r.right / C)); x++) g[y][x] = 1; };
        const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        while (tw.nextNode()) { const n = tw.currentNode; if (!n.textContent.trim() || eff(n.parentElement) < .3) continue; const rg = document.createRange(); rg.selectNodeContents(n); [...rg.getClientRects()].forEach(mark); }
        document.querySelectorAll('img,svg,video,canvas,i[data-i],.st,.phone,.guy,.card').forEach(e => { if (eff(e) >= .3 && !e.closest('.mgrid')) mark(e.getBoundingClientRect()); });
        const hgt = new Array(cols).fill(0); let best = 0;
        for (let y = 0; y < rows; y++) { for (let x = 0; x < cols; x++) hgt[x] = g[y][x] ? 0 : hgt[x] + 1;
          const st = []; for (let x = 0; x <= cols; x++) { const hh = x < cols ? hgt[x] : 0; while (st.length && hgt[st[st.length - 1]] >= hh) { const top = st.pop(); const wd = st.length ? x - st[st.length - 1] - 1 : x; best = Math.max(best, hgt[top] * wd); } st.push(x); } }
        empty = best / (rows * cols);
      }
      return { out, empty };
    }, t, H);
    for (const m of found.out) { const h = hits.get(m); if (h) h.last = t; else hits.set(m, { first: t, last: t }); }
    if (found.empty > .25) { bad++; console.log(`✖ empty area ≈ ${Math.round(found.empty * 100)}% of the post — fill it or tighten the layout`); }
  }
  await b.close();
  for (const [m, { first, last }] of hits) { bad++; console.log(first < 0 ? `✖ ${m}` : `✖ t=${first}${last > first ? '–' + last : ''}  ${m}`); }
  console.log(bad ? `\n${bad} problem(s) in ${basename(scene)}` : `✓ no overlaps in ${basename(scene)}`);
  process.exit(bad ? 1 : 0);
}
