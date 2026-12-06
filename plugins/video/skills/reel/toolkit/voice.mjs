// Voice-over for a scene. Lines live in the scene as hidden divs:  <div class="vo" data-t="0.3">يا جماعة، تعبتوا من الطوابير؟</div>
// Language comes from <html lang="ar|en">. Output: vo/01.mp3 … + vo/voice.json → synth.mjs mixes it in automatically.
//
//   node voice.mjs scene.html --estimate        characters + cost per provider (no API call)
//   node voice.mjs scene.html --list            voices you can pick for this language (needs the provider key)
//   VOICE=azure node voice.mjs scene.html       make the clips (cached: a line is only re-made when its text or voice changes)
//
// VOICE = elevenlabs | azure | openai | google | say | files     VOICE_ID = voice name/id (see references/voice.md)
// Keys come ONLY from the environment — never write them into files:
//   ELEVENLABS_API_KEY · AZURE_SPEECH_KEY + AZURE_SPEECH_REGION · OPENAI_API_KEY · GOOGLE_API_KEY
// VOICE=files uses your own recordings: vo/01.wav (or .mp3/.m4a), vo/02.wav … one per line, in order.
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';

const [scene, ...flags] = process.argv.slice(2);
if (!scene) { console.log('usage: node voice.mjs scene.html [--estimate|--list]'); process.exit(2); }
const src = fs.readFileSync(scene, 'utf8');
const lang = ((src.match(/<html[^>]*lang="([a-z]{2})/) || [])[1] || 'ar');
const lines = [...src.matchAll(/<div class="vo"[^>]*data-t="([\d.]+)"[^>]*>([\s\S]*?)<\/div>/g)]
  .map(m => ({ t: +m[1], text: m[2].replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim() })).filter(l => l.text);
if (!lines.length) { console.log('no <div class="vo" data-t="…"> lines in', scene); process.exit(1); }
const chars = lines.reduce((s, l) => s + l.text.length, 0);
const secs = chars / (lang === 'ar' ? 13 : 15);          // rough speaking speed, chars per second

// ---- prices: USD, checked 2026-12 — prices change, re-check the links in references/voice.md before quoting ----
const PRICE = [
  ['azure', 'Azure Neural (ar-SA Hamed/Zariyah, en-US …)', chars * 16 / 1e6, 'first 0.5M chars/month free'],
  ['google', 'Google Chirp 3 HD (ar-XA, en-US …)', chars * 30 / 1e6, 'first 1M chars/month free'],
  ['openai', 'OpenAI gpt-4o-mini-tts', secs / 60 * 0.015, 'per minute of audio, ~'],
  ['elevenlabs', 'ElevenLabs Multilingual v2 / v3', chars * 0.10 / 1000, 'API pay-as-you-go; Flash ≈ half'],
  ['say', 'macOS say (offline)', 0, 'robotic — drafts only'],
  ['files', 'your own recording / a voice artist', 0, 'artist ≈ $30–150 per 30 s spot'],
];
if (flags.includes('--estimate')) {
  console.log(`${lines.length} lines · ${chars} characters · ≈ ${secs.toFixed(0)} s of speech (${lang})\n`);
  for (const [k, name, usd, note] of PRICE) console.log(`${k.padEnd(11)} $${usd.toFixed(4).padStart(7)}   ×3 takes $${(usd * 3).toFixed(3).padStart(6)}   ${name} — ${note}`);
  const free = lines.map(l => l.t + l.text.length / (lang === 'ar' ? 13 : 15));
  lines.forEach((l, i) => { if (lines[i + 1] && free[i] > lines[i + 1].t) console.log(`\n⚠ line ${i + 1} probably runs into line ${i + 2} — move data-t or shorten it`); });
  process.exit(0);
}

const P = process.env.VOICE || 'say';
const DEF = {   // sensible default voices per language
  azure: { ar: 'ar-SA-HamedNeural', en: 'en-US-AndrewMultilingualNeural' },
  google: { ar: 'ar-XA-Chirp3-HD-Charon', en: 'en-US-Chirp3-HD-Charon' },
  openai: { ar: 'ash', en: 'ash' },
  elevenlabs: { ar: '', en: '' },   // pick one with --list; no safe default id
  say: { ar: 'Majed', en: 'Samantha' },
};
const VID = process.env.VOICE_ID || DEF[P]?.[lang] || '';
const need = k => { if (!process.env[k]) { console.log(`✖ set ${k} in your shell (export ${k}=…) — never put it in a file`); process.exit(1); } return process.env[k]; };
const az = () => `https://${need('AZURE_SPEECH_REGION')}.tts.speech.microsoft.com/cognitiveservices`;
const ok = async r => { if (!r.ok) { console.log(`✖ ${P} ${r.status}: ${(await r.text()).slice(0, 300)}`); process.exit(1); } return r; };

if (flags.includes('--list')) {
  if (P === 'azure') {
    const v = await (await ok(await fetch(`${az()}/voices/list`, { headers: { 'Ocp-Apim-Subscription-Key': need('AZURE_SPEECH_KEY') } }))).json();
    v.filter(x => x.Locale.startsWith(lang)).forEach(x => console.log(x.ShortName.padEnd(36), x.Gender, x.LocaleName));
  } else if (P === 'elevenlabs') {
    const h = { 'xi-api-key': need('ELEVENLABS_API_KEY') };
    const mine = await (await ok(await fetch('https://api.elevenlabs.io/v1/voices', { headers: h }))).json();
    mine.voices.forEach(x => console.log(x.voice_id, (x.name || '').padEnd(24), JSON.stringify(x.labels || {})));
    const lib = await (await ok(await fetch(`https://api.elevenlabs.io/v1/shared-voices?language=${lang}&page_size=30`, { headers: h }))).json();
    console.log('\nlibrary voices for', lang, '(add one to your account first, then use its id):');
    (lib.voices || []).forEach(x => console.log(x.voice_id, (x.name || '').padEnd(24), x.accent || '', x.gender || '', x.use_case || ''));
  } else if (P === 'google') {
    const v = await (await ok(await fetch(`https://texttospeech.googleapis.com/v1/voices?languageCode=${lang === 'ar' ? 'ar-XA' : 'en-US'}&key=${need('GOOGLE_API_KEY')}`))).json();
    v.voices.forEach(x => console.log(x.name.padEnd(36), x.ssmlGender));
  } else if (P === 'openai') console.log('alloy ash ballad coral echo fable nova onyx sage shimmer verse — all speak Arabic with an accent; set VO_STYLE for tone');
  else if (P === 'say') console.log(execFileSync('say', ['-v', '?']).toString().split('\n').filter(l => l.includes(lang === 'ar' ? 'ar_' : 'en_')).join('\n') || `no ${lang} voices installed — System Settings › Accessibility › Spoken Content › System voice › Manage Voices`);
  process.exit(0);
}

// ---- make clips ----
const out = join(dirname(scene), 'vo'); fs.mkdirSync(out, { recursive: true });
const STYLE = process.env.VO_STYLE || (lang === 'ar' ? 'Speak in a warm, upbeat Saudi (Najdi/Hijazi) dialect, like a friend recommending an app. Natural pace.' : 'Warm, upbeat, conversational, like a friend recommending an app.');
const esc = s => s.replace(/[<&>]/g, c => ({ '<': '&lt;', '&': '&amp;', '>': '&gt;' })[c]);

async function tts(text) {
  if (P === 'elevenlabs') {
    if (!VID) { console.log('✖ set VOICE_ID (node voice.mjs scene.html --list)'); process.exit(1); }
    const r = await ok(await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VID}?output_format=mp3_44100_128`, {
      method: 'POST', headers: { 'xi-api-key': need('ELEVENLABS_API_KEY'), 'content-type': 'application/json' },
      body: JSON.stringify({ text, model_id: process.env.VO_MODEL || 'eleven_multilingual_v2', voice_settings: { stability: .45, similarity_boost: .8, style: .3 } }) }));
    return Buffer.from(await r.arrayBuffer());
  }
  if (P === 'azure') {
    const loc = VID.split('-').slice(0, 2).join('-');
    const ssml = `<speak version="1.0" xml:lang="${loc}" xmlns:mstts="https://www.w3.org/2001/mstts"><voice name="${VID}"><prosody rate="${process.env.VO_RATE || '+5%'}">${esc(text)}</prosody></voice></speak>`;
    const r = await ok(await fetch(`${az()}/v1`, { method: 'POST', body: ssml, headers: {
      'Ocp-Apim-Subscription-Key': need('AZURE_SPEECH_KEY'), 'Content-Type': 'application/ssml+xml',
      'X-Microsoft-OutputFormat': 'audio-24khz-96kbitrate-mono-mp3', 'User-Agent': 'reel-voice' } }));
    return Buffer.from(await r.arrayBuffer());
  }
  if (P === 'openai') {
    const r = await ok(await fetch('https://api.openai.com/v1/audio/speech', { method: 'POST',
      headers: { Authorization: `Bearer ${need('OPENAI_API_KEY')}`, 'content-type': 'application/json' },
      body: JSON.stringify({ model: process.env.VO_MODEL || 'gpt-4o-mini-tts', voice: VID, input: text, instructions: STYLE, response_format: 'mp3' }) }));
    return Buffer.from(await r.arrayBuffer());
  }
  if (P === 'google') {
    const r = await ok(await fetch(`https://texttospeech.googleapis.com/v1/text:synthesize?key=${need('GOOGLE_API_KEY')}`, { method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ input: { text }, voice: { languageCode: VID.split('-').slice(0, 2).join('-'), name: VID }, audioConfig: { audioEncoding: 'MP3' } }) }));
    return Buffer.from((await r.json()).audioContent, 'base64');
  }
  if (P === 'say') {
    const tmp = join(out, '.say.aiff');
    try { execFileSync('say', ['-v', VID, '-o', tmp, text]); }
    catch { console.log(`✖ macOS voice "${VID}" not installed — run: node voice.mjs ${scene} --list`); process.exit(1); }
    const b = fs.readFileSync(tmp); fs.unlinkSync(tmp); return { aiff: b };
  }
  console.log(`✖ unknown VOICE=${P}`); process.exit(1);
}

const dur = f => +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString();
const old = fs.existsSync(join(out, 'voice.json')) ? JSON.parse(fs.readFileSync(join(out, 'voice.json'), 'utf8')) : [];
const manifest = [];
for (const [i, l] of lines.entries()) {
  const n = String(i + 1).padStart(2, '0');
  if (P === 'files') {
    const f = ['wav', 'mp3', 'm4a', 'aiff'].map(e => `${n}.${e}`).find(f => fs.existsSync(join(out, f)));
    if (!f) { console.log(`✖ missing vo/${n}.wav for line ${i + 1}: «${l.text}»`); process.exit(1); }
    manifest.push({ t: l.t, file: f, dur: dur(join(out, f)), text: l.text }); continue;
  }
  const key = createHash('sha1').update([P, VID, STYLE, l.text].join('|')).digest('hex').slice(0, 10);
  const file = `${n}-${key}.${P === 'say' ? 'wav' : 'mp3'}`, path = join(out, file);
  const prev = old.find(o => o.file === file);
  if (!fs.existsSync(path)) {
    const a = await tts(l.text);
    if (a.aiff) { const tmp = path + '.aiff'; fs.writeFileSync(tmp, a.aiff); execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', tmp, path]); fs.unlinkSync(tmp); }
    else fs.writeFileSync(path, a);
    console.log(`+ ${file}  «${l.text}»`);
  } else console.log(`= ${file}  (cached)`);
  manifest.push({ t: l.t, file, dur: prev?.dur || dur(path), text: l.text });
}
fs.writeFileSync(join(out, 'voice.json'), JSON.stringify(manifest, null, 1));
manifest.forEach((m, i) => { const nx = manifest[i + 1]; if (nx && m.t + m.dur > nx.t - .1) console.log(`⚠ line ${i + 1} ends at ${(m.t + m.dur).toFixed(2)} s but line ${i + 2} starts at ${nx.t} — move data-t or shorten the line`); });
const end = Math.max(...manifest.map(m => m.t + m.dur));
console.log(`✓ ${manifest.length} clips → vo/voice.json · voice ends at ${end.toFixed(2)} s — make the reel at least ${Math.ceil(end + 1.5)} s; synth.mjs mixes it in`);
