// node synth.mjs <scene.html> <dur> <video.mp4> <out.mp4> [pop|khaleeji]
// Pure-JS synth: SFX cued from the scene's data-attributes, peak-normalised, muxed.
// SFX only by default. MUSIC=1 adds a backing track in the named style (users disliked it so far).
// Voice-over: if vo/voice.json exists (node voice.mjs scene.html) it is mixed in, SFX duck under it. VOICE=off skips it.
// Extra one-off SFX: <body data-sfx="buzz@0.2,scratch@2.1,drip@0.85">  (names: keys of S below)
import fs from 'fs';
import { execFileSync, spawnSync } from 'child_process';

const [html, durS, vin, vout, kind] = process.argv.slice(2);
const D = +durS, SR = 44100, N = Math.ceil(D * SR);
const src = fs.readFileSync(html, 'utf8');
const L = new Float32Array(N), R = new Float32Array(N);   // final mix
const mus = new Float32Array(N);                           // music bus (mono, gets reverb + duck)
const send = new Float32Array(N);                          // reverb send
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const nz = () => rnd() * 2 - 1;
const mtof = m => 440 * 2 ** ((m - 69) / 12);

function add(buf, t0, fn, len, g = 1, rev = 0) {
  if (buf === mus && !process.env.MUSIC) return;
  const s0 = Math.floor(t0 * SR), n = Math.floor(len * SR);
  for (let i = 0; i < n; i++) {
    const j = s0 + i; if (j < 0 || j >= N) continue;
    const v = fn(i / SR) * g; buf[j] += v; if (rev) send[j] += v * rev;
  }
}
const sfx = (t0, fn, len, g = 1, pan = 0) => {
  const s0 = Math.floor(t0 * SR), n = Math.floor(len * SR);
  for (let i = 0; i < n; i++) {
    const j = s0 + i; if (j < 0 || j >= N) continue;
    const v = fn(i / SR) * g; L[j] += v * (1 - pan) ; R[j] += v * (1 + pan); send[j] += v * .15;
  }
};
const atk = (t, a = .004) => Math.min(1, t / a);

// ---------- instruments ----------
const marimba = (f, v = 1, d = 5) => t => atk(t, .002) * v * (Math.sin(2 * Math.PI * f * t) * Math.exp(-t * d) + .35 * Math.sin(2 * Math.PI * f * 3.93 * t) * Math.exp(-t * d * 4) + .15 * Math.sin(2 * Math.PI * f * 9.2 * t) * Math.exp(-t * 40));
const bass = (f, v = 1, d = 3) => t => atk(t, .006) * v * Math.tanh(1.6 * (Math.sin(2 * Math.PI * f * t) + .3 * Math.sin(4 * Math.PI * f * t))) * Math.exp(-t * d);
const kick = (v = 1) => t => v * Math.sin(2 * Math.PI * (45 * t + 70 / 30 * (1 - Math.exp(-t * 30)))) * Math.exp(-t * 9) * atk(t, .002);
function hp(fn, a = .85) { let px = 0, py = 0; return t => { const x = fn(t); const y = a * (py + x - px); px = x; py = y; return y; }; }
function lp(fn, a = .3) { let y = 0; return t => (y += a * (fn(t) - y)); }
const clap = (v = 1) => hp(t => v * nz() * (Math.exp(-t * 60) + .7 * Math.exp(-Math.max(0, t - .012) * 55) * (t > .012) + .5 * Math.exp(-Math.max(0, t - .024) * 18) * (t > .024)), .7);
const shaker = (v = 1) => hp(t => v * nz() * atk(t, .01) * Math.exp(-t * 45), .95);
const doum = (v = 1) => t => v * atk(t, .002) * (Math.sin(2 * Math.PI * (70 * t + 60 / 18 * (1 - Math.exp(-t * 18)))) * Math.exp(-t * 7) + .2 * nz() * Math.exp(-t * 90));
const tak = (v = 1) => t => v * atk(t, .001) * (.6 * Math.sin(2 * Math.PI * 420 * t) * Math.exp(-t * 35) + .7 * nz() * Math.exp(-t * 70));
function pluck(f, v = 1, decay = .996, bright = .5) {   // Karplus-Strong oud-ish
  const p = Math.max(2, Math.round(SR / f)); const b = new Float32Array(p);
  for (let i = 0; i < p; i++) b[i] = nz() * (1 - bright) + (i < p / 2 ? 1 : -1) * bright;
  let k = 0, prev = 0;
  return () => { const x = b[k]; const y = decay * .5 * (x + prev); prev = x; b[k] = y; k = (k + 1) % p; return x * v; };
}
const pad = (fs_, v = 1, len = 2) => t => v * Math.min(1, t / .4) * Math.min(1, (len - t) / .5) * fs_.reduce((s, f) => s + Math.sin(2 * Math.PI * f * t) + .3 * Math.sin(2 * Math.PI * f * 1.004 * t), 0) / fs_.length;

// ---------- SFX ----------
const S = {
  click: () => sfx(cur, t => atk(t, .001) * (.7 * Math.sin(2 * Math.PI * 1100 * t) * Math.exp(-t * 90) + .5 * Math.sin(2 * Math.PI * 180 * t) * Math.exp(-t * 60)), .08, .45),
  pop: () => sfx(cur, t => atk(t, .002) * Math.sin(2 * Math.PI * (380 * t + 520 * (1 - Math.exp(-t * 30)) / 30 * 30 * t)) * Math.exp(-t * 28), .16, .4),
  boing: () => sfx(cur, t => atk(t, .004) * Math.sin(2 * Math.PI * (330 * t + 220 * t * t * 2.5)) * Math.exp(-t * 9) * (1 + .15 * Math.sin(2 * Math.PI * 12 * t)), .35, .28, cur % 2 ? .25 : -.25),
  ding: () => sfx(cur, t => [1568, 2093].reduce((s, f, i) => s + Math.sin(2 * Math.PI * f * Math.max(0, t - i * .09)) * Math.exp(-Math.max(0, t - i * .09) * 5) * (t > i * .09), 0) * .5, 1, .45),
  success: () => [0, .08, .16, .26].forEach((o, i) => sfx(cur + o, marimba(mtof([72, 76, 79, 84][i]), 1, 4), 1.2, .45)),
  sparkle: () => { for (let i = 0; i < 10; i++) sfx(cur + i * .045, t => Math.sin(2 * Math.PI * (2400 + 900 * rnd()) * t) * Math.exp(-t * 25), .2, .14, nz() * .7); },
  whoosh: () => sfx(cur, lp(t => nz() * Math.sin(Math.PI * Math.min(1, t / .3)) ** 3, .08), .3, .5),
  buzz: () => sfx(cur, t => Math.sin(2 * Math.PI * 150 * t) * (.5 + .5 * Math.sin(2 * Math.PI * 9 * t)) * Math.min(1, t / .02) * Math.min(1, (.7 - t) / .1), .7, .35),
  scratch: () => sfx(cur, lp(t => nz() * Math.exp(-t * 10) * atk(t, .01), .2), .25, .2),
  drip: () => sfx(cur, t => Math.sin(2 * Math.PI * (1400 * t - 900 * t * t * 4)) * Math.exp(-t * 30), .15, .5),
  tick: () => sfx(cur, t => Math.sin(2 * Math.PI * 2200 * t) * Math.exp(-t * 160), .03, .1),
  hit: () => { sfx(cur, kick(1.3), .55, .6); sfx(cur, lp(t => nz() * Math.exp(-t * 16) * atk(t, .002), .22), .35, .4); },   // slam word
  riser: () => { const f = lp(() => nz(), .06); sfx(cur, t => f(t) * (t / .8) ** 2.2 * (t < .78 ? 1 : (.8 - t) / .02), .8, .45); }, // put it 0.8 s before a slam: data-sfx="riser@2.0"
};
// Real recorded SFX win over the synth: drop assets/sfx/<name>.wav (any format ffmpeg reads:
// .wav/.mp3/.ogg/.flac) into the project folder and that cue uses it. See references/sources.md.
const SAMPLES = {};
for (const n of Object.keys(S)) {
  const f = ['wav', 'mp3', 'ogg', 'flac'].map(e => `assets/sfx/${n}.${e}`).find(fs.existsSync);
  if (!f) continue;
  const raw = execFileSync('ffmpeg', ['-v', 'error', '-i', f, '-ac', '1', '-ar', String(SR), '-f', 'f32le', '-']);
  SAMPLES[n] = new Float32Array(raw.buffer, raw.byteOffset, raw.length / 4);
}
const GAIN = { click: .45, pop: .4, boing: .3, ding: .4, success: .45, sparkle: .3, whoosh: .4, buzz: .35, scratch: .25, drip: .45, tick: .12, hit: .6, riser: .35 };
let cur = 0; const at = (t, name) => {
  cur = t; const smp = SAMPLES[name];
  if (!smp) return S[name]();
  let pk = 0; for (const v of smp) pk = Math.max(pk, Math.abs(v));
  const k = (GAIN[name] || .4) / (pk || 1);                     // level-match samples to the synth set
  sfx(t, x => smp[Math.floor(x * SR)] || 0, smp.length / SR, k, name === 'boing' ? (t % 2 ? .25 : -.25) : 0);
};
if (Object.keys(SAMPLES).length) console.log('samples:', Object.keys(SAMPLES).join(' '));

// ---------- cues from the scene ----------
const num = re => [...src.matchAll(re)].map(m => +m[1]);
const tagsT = [...src.matchAll(/<div class="([^"]*)"[^>]*?data-t="([\d.]+)"/g)].map(m => ({ c: m[1], t: +m[2] }));
const scenes = num(/class="scene[^>]*data-a="([\d.]+)"/g).filter(t => t > 0);
const endT = +(src.match(/class="scene endc" data-t="([\d.]+)"/) || [])[1];
for (const { c, t } of tagsT) {
  if (/\bvo\b/.test(c)) continue;
  if (/\btap\b/.test(c)) at(t + .05, 'click');
  else if (/\bsw\b/.test(c)) at(t, 'hit');
  else if (/\bst\b/.test(c)) at(t, 'pop');
  else if (/\bguy\b/.test(c)) at(t, 'boing');
  else if (/\bconfetti\b/.test(c)) at(t, 'sparkle');
  else if (/\bpop\b/.test(c)) at(t, 'pop');
  else if (/\bcap\b/.test(c) && /class="[^"]*\bkin\b/.test((src.match(/<body[^>]*>/) || [''])[0])) at(t, 'tick');
}
num(/class="notif" data-on="([\d.]+)"/g).forEach(t => at(t, 'ding'));
num(/data-tap="([\d.]+)"/g).forEach(t => at(t, 'click'));
num(/data-ok="([\d.]+)"/g).forEach(t => at(t, 'success'));
scenes.forEach(t => at(t - .16, 'whoosh'));
if (endT) at(endT - .16, 'whoosh');

// one-off SFX from <body data-sfx>
((src.match(/<body[^>]*data-sfx="([^"]+)"/) || [])[1] || '').split(',').filter(Boolean).forEach(x => { const [n, t] = x.trim().split('@'); if (S[n]) at(+t, n); });

// ---------- voice-over (made by voice.mjs → vo/voice.json) ----------
// The voice sits in the centre and is the loudest thing; SFX duck to ~40% while someone is talking.
const V = new Float32Array(N), talk = new Float32Array(N);
const voDir = ['vo', html.replace(/[^/]*$/, '') + 'vo'].find(d => fs.existsSync(d + '/voice.json'));
if (voDir && process.env.VOICE !== 'off') {
  const lines = JSON.parse(fs.readFileSync(voDir + '/voice.json', 'utf8'));
  for (const { t, file } of lines) {
    const raw = execFileSync('ffmpeg', ['-v', 'error', '-i', voDir + '/' + file, '-ac', '1', '-ar', String(SR), '-f', 'f32le', '-']);
    const c = new Float32Array(raw.buffer, raw.byteOffset, raw.length / 4);
    let pk = 0; for (const v of c) pk = Math.max(pk, Math.abs(v));
    const s0 = Math.floor(t * SR);
    for (let i = 0; i < c.length; i++) { const j = s0 + i; if (j >= 0 && j < N) { V[j] += c[i] / (pk || 1); talk[j] = 1; } }
  }
  // smooth the talk gate: 60 ms attack, 300 ms release
  let e = 0; const a = 1 / (.06 * SR), r = 1 / (.3 * SR);
  for (let i = 0; i < N; i++) { e += talk[i] > e ? a : -r; e = Math.max(0, Math.min(1, e)); talk[i] = e; }
  console.log('voice:', lines.length, 'lines from', voDir);
}
const VG = +(process.env.VO_GAIN || 1.1);

// ---------- music (only with MUSIC=1) ----------
const okT = num(/data-ok="([\d.]+)"/g)[0];
const payT = num(/class="paywrap" data-t="([\d.]+)"/g)[0];
let duck = t => 1;

if (kind === 'pop') {
  // bright marimba pop, F major, 116 bpm. Hook: sparse + phone buzz; groove drops at first scene cut.
  const bpm = 116, B = 60 / bpm, drop = scenes[0];
  [[.25, 65], [1.2, 64], [1.7, 60], [2.5, 62]].forEach(([t, m]) => add(mus, t, marimba(mtof(m + 12), .7, 3), 1.5, .5, .3));
  add(mus, 0, pad([mtof(53), mtof(60), mtof(64)], .35, drop), drop, .5, .4);
  const prog = [[53, [65, 69, 72, 76]], [48, [64, 67, 72, 76]], [50, [62, 65, 69, 74]], [46, [62, 65, 70, 74]]]; // F C Dm Bb
  const arp = [0, 2, 1, 3, 2, 0, 3, 1];
  for (let bar = 0; ; bar++) {
    const t0 = drop + bar * 4 * B; if (t0 >= endT) break;
    const [root, ch] = prog[bar % 4];
    for (let b = 0; b < 4; b++) {
      const tb = t0 + b * B; if (tb >= endT) break;
      add(mus, tb, kick(1), .35, b % 2 ? .45 : .7);
      if (b % 2) add(mus, tb, clap(1), .25, .45, .25);
      add(mus, tb + B / 2, shaker(1), .08, .18); add(mus, tb, shaker(1), .06, .1);
      add(mus, tb + (b === 3 ? B * .5 : 0), bass(mtof(root - 12 + (b === 2 ? 12 : 0)), 1, 4), B * .9, .5);
      for (let h = 0; h < 2; h++) { const n = ch[arp[(b * 2 + h) % 8]]; if ((bar + b + h) % 5 !== 4) add(mus, tb + h * B / 2, marimba(mtof(n), .9, 6), .8, .32, .2); }
    }
  }
  // payment: music dips, then a hit on success
  duck = t => (t > payT && t < okT) ? .45 : 1;
  add(mus, okT, pad([mtof(65), mtof(69), mtof(72), mtof(77)], .6, 1.6), 1.6, .4, .5);
  // end chord + marimba roll
  for (let i = 0; i < 6; i++) add(mus, endT + i * .07, marimba(mtof([65, 69, 72, 77, 81, 84][i]), 1, 2.5), 2.5, .4, .4);
  add(mus, endT, pad([mtof(53), mtof(65), mtof(69), mtof(72)], .5, D - endT), D - endT, .5, .5);
  add(mus, endT, bass(mtof(41), 1, 1.2), 2.5, .5);
} else if (kind === 'khaleeji') {
  // khaleeji groove, 100 bpm, D hijaz oud plucks; hook = drips + drone suspense.
  const bpm = 100, B = 60 / bpm, drop = scenes[0];
  add(mus, 0, pad([mtof(38), mtof(45), mtof(50)], .5, drop), drop, .5, .4);
  const hook = [[0.4, 62], [1.0, 63], [1.6, 66], [2.4, 67], [3.0, 66], [3.3, 63]];
  hook.forEach(([t, m]) => { const p = pluck(mtof(m), 1, .995, .35); add(mus, t, () => p(), 1.4, .38, .35); });
  // pattern per bar (16ths): doum / tak / clap
  const DO = [0, 6, 10], TA = [3, 4, 8, 12, 14], CL = [4, 7, 12, 15];
  const scale = [62, 63, 66, 67, 69, 70, 72, 74];   // D hijaz
  const phrase = [[0, 0], [2, 1], [3, 2], [4, 3], [6, 2], [8, 4], [10, 3], [11, 2], [12, 1], [14, 0]];
  const phrase2 = [[0, 4], [2, 5], [3, 4], [4, 3], [6, 4], [8, 2], [10, 1], [12, 0], [13, 1], [14, 0]];
  const roots = [38, 38, 43, 36];
  const S16 = B / 4;
  for (let bar = 0; ; bar++) {
    const t0 = drop + bar * 4 * B; if (t0 >= endT) break;
    for (let s = 0; s < 16; s++) {
      const t = t0 + s * S16 + (s % 2 ? S16 * .12 : 0); if (t >= endT) break;   // a little swing
      if (DO.includes(s)) add(mus, t, doum(1), .4, .75);
      if (TA.includes(s)) add(mus, t, tak(1), .15, .32, .15);
      if (bar % 2 === 1 && CL.includes(s)) add(mus, t, clap(1), .25, .4, .3);
      if (s % 2 === 0) add(mus, t, shaker(1), .06, .09);
    }
    add(mus, t0, bass(mtof(roots[bar % 4]), 1, 2.2), B * 2, .55);
    add(mus, t0 + 2.5 * B, bass(mtof(roots[bar % 4] + 7), 1, 4), B, .4);
    const ph = bar % 4 === 3 ? phrase2 : phrase;
    if (bar % 4 !== 2) ph.forEach(([s, d]) => { const t = t0 + s * S16; if (t < endT) { const p = pluck(mtof(scale[d] + (bar % 8 > 3 ? 12 : 0)), 1, .994, .4); add(mus, t, () => p(), .9, .3, .3); } });
  }
  duck = t => (t > payT && t < okT) ? .5 : 1;
  // end: oud strum + drone
  [50, 57, 62, 66, 69, 74].forEach((m, i) => { const p = pluck(mtof(m), 1, .9985, .3); add(mus, endT + i * .05, () => p(), D - endT, .3, .4); });
  add(mus, endT, pad([mtof(38), mtof(50), mtof(57)], .5, D - endT), D - endT, .45, .4);
  add(mus, endT, doum(1), .5, .9);
}

// ---------- reverb (Schroeder) on send ----------
const combs = [1557, 1617, 1491, 1422].map(n => ({ b: new Float32Array(n), k: 0 }));
const aps = [225, 556].map(n => ({ b: new Float32Array(n), k: 0 }));
const fadeOut = t => Math.min(1, (D - t) / 1.2);
for (let i = 0; i < N; i++) {
  const t = i / SR;
  let x = send[i] * .25, y = 0;
  for (const c of combs) { const o = c.b[c.k]; c.b[c.k] = x + o * .8; c.k = (c.k + 1) % c.b.length; y += o; }
  for (const a of aps) { const o = a.b[a.k]; const out = -.5 * y + o; a.b[a.k] = y + .5 * out; a.k = (a.k + 1) % a.b.length; y = out; }
  const m = mus[i] * .55 * duck(t) * Math.min(1, t / .05);
  const f = fadeOut(t);
  const dk = 1 - .6 * talk[i], v = V[i] * VG;
  L[i] = ((L[i] + m + y * .3) * dk + v) * f; R[i] = ((R[i] + m + y * .28) * dk + v) * f;
}

// ---------- write wav ----------
let peak = 0; for (let i = 0; i < N; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
if (!isFinite(peak) || peak === 0) throw new Error('bad mix, peak=' + peak);
const g = .63 / peak, buf = Buffer.alloc(44 + N * 4);
buf.write('RIFF', 0); buf.writeUInt32LE(36 + N * 4, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16);
buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 4, 28);
buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { buf.writeInt16LE(Math.round(L[i] * g * 32767), 44 + i * 4); buf.writeInt16LE(Math.round(R[i] * g * 32767), 46 + i * 4); }
const wav = `audio-${kind || 'sfx'}.wav`; fs.writeFileSync(wav, buf);
console.log('peak', peak.toFixed(2), 'cues', tagsT.length);
// LUFS=-14 → two-pass loudnorm to a social-ready level (−14 LUFS, −3.5 dBTP). Default: leave the soft −4 dBFS peak mix.
let af = [];
if (process.env.LUFS) {
  const I = process.env.LUFS, probe = spawnSync('ffmpeg', ['-hide_banner', '-i', wav, '-af', `loudnorm=I=${I}:TP=-3.5:LRA=11:print_format=json`, '-f', 'null', '-']).stderr.toString();
  const m = JSON.parse(probe.slice(probe.lastIndexOf('{'), probe.lastIndexOf('}') + 1));
  af = ['-af', `loudnorm=I=${I}:TP=-3.5:LRA=11:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true,alimiter=limit=0.6:level=false,aresample=48000`];
}
execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', vin, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', ...af, '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', vout]);
console.log('wrote', vout);
