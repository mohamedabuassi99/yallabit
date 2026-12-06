// node doctor.mjs — checks everything the reel toolkit needs and installs the npm part.
import { execSync, spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { findChrome } from './chrome.mjs';
let bad = 0;
const ok = (m) => console.log('✓ ' + m), no = (m, fix) => { bad++; console.log('✖ ' + m + '\n    → ' + fix); };
const major = +process.versions.node.split('.')[0];
major >= 18 ? ok('Node ' + process.versions.node) : no('Node ' + process.versions.node + ' (need 18+)', 'https://nodejs.org');
const ch = findChrome();
ch ? ok('Browser: ' + ch) : no('Chrome / Chromium / Edge not found', 'install Google Chrome, or set CHROME=/path/to/chrome');
const ff = spawnSync('ffmpeg', ['-version']);
if (ff.status === 0) {
  const v = ff.stdout.toString().split('\n')[0]; ok(v.slice(0, 40));
  const f = spawnSync('ffmpeg', ['-hide_banner', '-filters']).stdout.toString();
  /loudnorm/.test(f) ? ok('ffmpeg loudnorm') : no('ffmpeg without loudnorm', 'install a full ffmpeg build');
} else no('ffmpeg not found', { darwin: 'brew install ffmpeg', win32: 'winget install ffmpeg', linux: 'sudo apt install ffmpeg' }[process.platform] || 'install ffmpeg');
if (!existsSync('node_modules/puppeteer-core')) {
  console.log('… npm install (puppeteer-core, no browser download)');
  try { execSync('npm i --no-audit --no-fund --loglevel=error', { stdio: 'inherit' }); ok('npm packages'); }
  catch { no('npm install failed', 'run `npm i` in this folder and read the error'); }
} else ok('npm packages');
console.log(bad ? `\n${bad} problem(s). Fix them, then run node doctor.mjs again.` : '\nReady. يلا');
process.exit(bad ? 1 : 0);
