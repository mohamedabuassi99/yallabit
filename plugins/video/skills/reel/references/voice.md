# Voice-over (Arabic or English)

Optional. Most people watch reels muted, so captions stay; the voice is a layer on top.
Default is **no voice** — ask the user (step 0b) and only add it when they want it.

## How it works

1. Write the spoken lines in the scene, hidden, timed like captions:
   ```html
   <div class="vo" data-t="0.3">تعبت من الطوابير؟</div>
   <div class="vo" data-t="3.1">مع التطبيق، تحجز بضغطة وحدة.</div>
   ```
   Language = `<html lang="ar">` / `lang="en"`.
2. `node voice.mjs scene.html --estimate` → characters, seconds, cost per provider, and lines that would run into each other.
3. `VOICE=azure node voice.mjs scene.html` → `vo/01-xxxx.mp3 …` + `vo/voice.json` (cached per line).
4. `node synth.mjs …` as usual — it finds `vo/voice.json`, centres the voice, makes it the loudest layer and ducks SFX to ~40 % under it. `VOICE=off` to skip, `VO_GAIN=1.3` for louder.

Keys only from the shell (`export AZURE_SPEECH_KEY=…`). Never write a key into a scene, BRAND.md, a script or git.

## Where the voice comes from — pick by need

| Source | `VOICE=` | Arabic quality | Cost for one 30 s reel (~450 Arabic chars) | Best for |
|---|---|---|---|---|
| Azure Neural | `azure` | Good, clear Saudi-accented MSA: `ar-SA-HamedNeural` (m), `ar-SA-ZariyahNeural` (f). Also `ar-AE-`, `ar-KW-`, `ar-EG-` … | ≈ **$0.007** (0.5M chars/month free → effectively free) | Default. Cheap, reliable, many Gulf locales |
| ElevenLabs | `elevenlabs` | Most natural / emotional; library has Saudi & Khaleeji dialect voices (`--list` shows `accent`) | ≈ **$0.05** (×3 takes ≈ $0.15) | Hero ads where the voice must feel human |
| Google Chirp 3 HD | `google` | Natural, but `ar-XA` = generic MSA | ≈ **$0.014** (free tier first) | If the project is already on Google Cloud |
| OpenAI gpt-4o-mini-tts | `openai` | Steerable tone via `VO_STYLE`, Arabic has a foreign accent | ≈ **$0.01** | English reels, quick tests |
| macOS `say` | `say` | Robotic (`Majed` if installed) | free, offline | Timing drafts only — never ship |
| Own recording / voice artist | `files` | Real Saudi voice, any dialect | free / ≈ $30–150 per spot (Fiverr, Voices.com, local studios) | Brand voice, founders, very local tone |

English: Azure `en-US-AndrewMultilingualNeural` / `en-US-AvaMultilingualNeural`, ElevenLabs library, OpenAI `ash`/`coral` all sound good.

Prices change — re-check before quoting a client:
- ElevenLabs API: https://elevenlabs.io/pricing/api
- Azure Speech: https://azure.microsoft.com/en-us/pricing/details/speech/
- Google TTS: https://cloud.google.com/text-to-speech/pricing
- OpenAI TTS: https://developers.openai.com/api/docs/models/gpt-4o-mini-tts

Rule of thumb: the voice is **cents per video**. Retakes (3–5 per line) are the real multiplier, and still under $1 even on ElevenLabs. A human artist is the only real cost.

## Choosing the voice

- Ask: male/female? Which dialect (Saudi, another Gulf country, Levantine, Egyptian) or MSA (فصحى)? Energetic or calm? Match BRAND.md tone.
- The voice's locale matches the script's dialect: a Kuwaiti script needs `ar-KW-…`, an Egyptian one `ar-EG-…`. Voice ids per dialect are in `story/references/dialects/<dialect>.md`.
- `--list` the provider, pick 2–3, make the first line with each (`VOICE_ID=… node voice.mjs`), let the user listen, keep one. Write it into BRAND.md (`Voice: azure ar-SA-HamedNeural`) so every reel sounds the same.
- One voice per brand. Don't mix providers inside one reel.

## Writing for the ear (Arabic)

- Short lines: ≤ 2 s each, one idea. ~13 Arabic chars ≈ 1 s.
- Numbers as words: «خمسين ريال» not «50 ر.س» (TTS misreads symbols and currency signs).
- Add tashkeel only on words it gets wrong: «حَجْز»، «تُدفع». Re-generate just that line.
- Saudi words help the dialect even on MSA voices: «يا جماعة»، «بضغطة وحدة»، «خلاص».
- The caption doesn't have to be word-for-word, but say the same thing — never two different messages.
- Brand/app names: write them how they're said (Latin names in Arabic letters if it mispronounces).
- Leave ~0.3 s of air before scene cuts; `voice.mjs` warns when a line runs into the next.
- No claims in the voice that BRAND.md doesn't allow (same "Words to avoid" list as captions).
