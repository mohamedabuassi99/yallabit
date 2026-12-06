// node lint.mjs scene.html [screens/*.html …]  — exit 1 on errors
// Catches the things that make a reel look cheap: emojis, "128 ر.س"-style money, leftover *asterisks*, missing icons.js.
import { readFileSync } from 'node:fs';

const files = process.argv.slice(2);
if (!files.length) { console.log('usage: node lint.mjs scene.html [screens/*.html …]'); process.exit(2); }

const EMOJI = /(?:\p{Extended_Pictographic}|\p{Regional_Indicator})/u;
const OK_GLYPHS = new Set(['★', '☆', '•', '©', '®', '™', '↗', '←', '→', '↑', '↓']);
const MONEY = /\d[\d,.٬٫]*\s*(?:ر\.?\s?س|ريال|SAR|SR|د\.?إ|AED|درهم|د\.?ك|KWD|ر\.?ق|QAR|USD|\$|€|£)|(?:SAR|SR|AED|USD|\$|€|£)\s*\d/;
let errors = 0, warns = 0;
const err = (f, n, m, l) => { errors++; console.log(`✖ ${f}:${n}  ${m}\n    ${l.trim().slice(0, 140)}`); };
const warn = (f, n, m, l) => { warns++; console.log(`⚠ ${f}:${n}  ${m}\n    ${l.trim().slice(0, 140)}`); };

for (const f of files) {
  const src = readFileSync(f, 'utf8');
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
    if (!inStyle && MONEY.test(noMoney.replace(/<[^>]+>/g, ' ')))
      err(f, n, 'money as plain text — use <span class="money" data-cur="SAR">128</span>', l);
    if (/class="cap"/.test(l) && /\*[^\s*<]+\*/.test(l)) err(f, n, 'caption has *word* — only a leading * marks the accent word', l);
  });
  if (/data-i=|class="money"/.test(src) && !/icons\.js/.test(src)) { errors++; console.log(`✖ ${f}  uses icons/money but doesn't load icons.js (add <script src="icons.js"> before common.js)`); }
  if (/class="st [^"]*"[^>]*>[^<]{0,3}<\/div>/.test(src)) warn(f, 0, 'empty sticker', '');
}
console.log(errors || warns ? `\n${errors} error(s), ${warns} warning(s)` : '✓ lint clean');
process.exit(errors ? 1 : 0);
