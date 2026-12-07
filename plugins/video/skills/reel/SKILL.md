---
name: reel
description: Make a finished vertical video (1080×1920 MP4) or a 4:5 post (1080×1350 JPEG) — an app or product promo, an idea with no screens, or a story with characters and dialogue from the story skill — for ANY project in that project's own brand — its logo, colours, fonts and tone are picked up automatically from .claude/brand/BRAND.md (made by brand-scan) — with real app screens, short Saudi-dialect captions, sound effects and an optional Arabic or English voice-over, rendered locally from HTML scenes. Use when the user asks for a video, reel, TikTok/Snap/Shorts ad, promo or demo of a product or feature ("سوّ فيديو", "ريلز عن ميزة…", "إعلان سناب"), in Arabic or English.
---

# reel

One video. The project's brand. Rendered locally. You build it end to end and send the MP4.

## 0. Know the brand first (automatic)
1. Look for `.claude/brand/BRAND.md` in the project.
   - **Found** → use it. Don't ask about colours or logo.
   - **Not found** → run the **brand-scan** skill first, then come back.
2. If the project has its own video or marketing skill or notes (BRAND.md lists them under Sources, e.g. `.claude/skills/<x>-video/`), **read them too.**
   - **The project wins on:** claims, numbers, audience, words to avoid, CTA, brand colours.
   - **This skill wins on:** how the video is built (hook, pace, captions, sound, QA).
3. If there's a `story.md` (from the **story** skill), build from it. No story → write the beats yourself (§4), or run **story** first for anything longer than one feature.

## 0b. Ask, don't guess
Before building, check you have the material. **Whatever you can't find, ask for in one message** (short, numbered) and wait:

| Need | Look first | Ask if missing |
|---|---|---|
| Screens of the flow | `assets/app/`, golden tests, Playwright, the running app | «ارسل سكرين شوتس للخطوات، أو سجّل الشاشة وأنا أقص منها» |
| Logo for dark bg + icon | BRAND.md | «ارسل اللوقو PNG شفاف أو SVG (ونسخة للخلفية الغامقة إن وجدت)» |
| Product photos / real images (for non-app products) | project `assets/`, `public/` | «عندك صور للمنتج أو المكان؟» |
| Style reference (always ask once) | — | «فيه فيديو يعجبك أسلوبه؟ ارسل الملف أو رابط يوتيوب/تيك توك/انستا» |
| Numbers, prices, claims | BRAND.md → Claims | «فيه رقم أو سعر مسموح نعرضه؟» |
| CTA + where it goes | BRAND.md / story.md | «وش تبي الناس تسوي بالنهاية؟ وين بينزل الفيديو؟» |
| Voice-over? | BRAND.md → Voice | «تبي صوت يحكي؟ عربي ولا إنجليزي؟ رجّال ولا بنت؟ لهجة سعودية ولا فصحى؟» (default: no voice) |
| Images BRAND.md marks «صور غير مؤكدة» | BRAND.md | «هالصورة لكم ولا ستوك؟» — don't use it until they answer |

- Screen recording sent → pull frames: `ffmpeg -i rec.mov -vf "fps=2,scale=704:-2" assets/app/rec-%03d.png`, pick the clean ones.
- Reference video or link sent → `python3 "${CLAUDE_PLUGIN_ROOT}/tools/ref_study.py" "<file or link>" --out <scratchpad>/ref` gives cuts per 10 s, `hook.jpg` and `shots.jpg`. Open both, match its **pace and devices**, never its words, characters, music or look.
- No screens at all and the user has none → **idea mode** (§ Idea mode). Say so before you build.
- A story with characters and dialogue (`story.md` has «## الشخصيات») → **story mode** (§ Story mode). Don't ask the user for pictures of the characters: draw them.
- Only if the user says «كمّل» / "just do it": use what you have, write the gaps as **افتراضات** in your reply.

## 1. Hard rules
- **Real app only** (in app mode). Real screens: screenshots, Flutter golden or widget tests that write PNGs, or Playwright on the web app. No invented UI, no simulator recording. Mobile before web when both exist.
- **No real people's data.** Use partial names (`أبو نـ…`), masked phones, and `•••• 4242`. Mask in the data you render from, not with blur boxes.
- **Claims only from the project.** Only what BRAND.md or the project's notes allow. No invented numbers, customers, ratings, prices or "available on the App Store" unless the project says it's true.
- **No third-party brands.** Use a neutral payment sheet (lock icon + «الدفع الآمن»), not a real gateway's look.
- **No emojis** in captions, stickers, bubbles or mock screens. Use the icon set (`<i data-i="bell"></i>`, ~90 icons, `reelIcons.list`). Need one that isn't there → draw it in `toolkit/icons.js` in the same style (24 grid, 1.8 stroke, round). Real app screenshots stay as they are.
- **Money is never plain text.** `<span class="money" data-cur="SAR">128</span>` draws the official Riyal sign (U+20C1) to the left of the number, with grouping. `data-cur` = SAR AED KWD QAR BHD OMR JOD EGP USD EUR GBP…; `data-digits="ar"` for Arabic-Indic digits; `data-dec="2"` for halalas. Use the project's currency from BRAND.md; unknown → ask.
- **Sound = sound effects, no music.** Voice-over only when the user asked for it (`references/voice.md`). Captions stay even with a voice.
- **1080×1920, 30 fps, H.264 + AAC, faststart.** 20–40 s usually. Make it longer only if the story needs it.
- **Never repeat a style.** Each video gets a different device (see Variety) and says which one.

## 2. Words (captions + voice)
- **The audience's dialect** (default Saudi white), like talking to a friend. Other dialects: `${CLAUDE_PLUGIN_ROOT}/skills/story/references/dialects/` (Gulf by country, Levantine, Egyptian, فصحى). One dialect per video, and the voice-over matches it. Not فصحى news, not a literal translation. If you can't say a line out loud naturally, rewrite it.
- One idea per line. Verb first. No hype words (ثوري، الأفضل، سيغير حياتك).
- Tech or product words the users say in English stay in English.
- The first 1–2 s show or say **the pain or the payoff**. Never open with a logo, a greeting, or «في هذا الفيديو».
- If the project's notes set a different dialect or forbid words, follow them.

| ❌ | ✅ |
|---|---|
| قم بتسجيل الدخول للتطبيق | ادخل التطبيق |
| يمكنك الآن دفع المستحقات بسهولة | ادفع بضغطة |
| نتمنى أن ينال إعجابكم | (احذفها) |

## 3. Set up
```bash
cp -R "<this skill>/toolkit" ~/Desktop/<project>-video && cd ~/Desktop/<project>-video && node doctor.mjs
```
`doctor.mjs` checks Node 18+, a Chrome/Chromium/Edge browser (any OS; `CHROME=/path` overrides) and ffmpeg, and runs `npm i`. If it prints ✖, tell the user the exact fix it shows (in their language) and stop until it passes. Every scene (and every HTML mock screen) loads `icons.js` before `common.js`:
```html
<link rel="stylesheet" href="common.css"><link rel="stylesheet" href="brand.css">
…
<script src="icons.js"></script><script src="common.js"></script>
```
Then make **`brand.css`** from BRAND.md and link it after `common.css` in every scene:
```css
:root{--brand:<primary>;--brand-hi:<primary 10% lighter>;--brand-lo:<primary 25% darker>;--accent:<accent-on-dark>}
/* project fonts, if BRAND.md gives files: T = display, P = body */
@font-face{font-family:T;font-weight:700;src:url(assets/brand/<Display-Bold>.woff2)}
@font-face{font-family:P;font-weight:400;src:url(assets/brand/<Body-Regular>.ttf)}
```
- Copy the logos into `assets/brand/`: the dark-bg logo for the end card and the icon for notifications.
- If BRAND.md has no font files, keep the bundled Tajawal and IBM Plex Sans Arabic.

## 4. Workflow
1. **Story in 5–8 beats:** pain hook (0–3 s), then the flow in the app (one beat per screen), then the payoff, then the end card (dark-bg logo + one CTA from the project).
2. **Screens:** get real renders of each step into `assets/app/`.
   **Then read every image there** (open it, look) against BRAND.md → Claims and Words to avoid: fees, commission, prices, "free", real names/phones, test data, another brand's UI. A screen that shows something the brand can't say → add its filename to `assets/app/.exclude` (one per line, `# why`), re-render it with clean data or drop that beat. lint rejects any scene that uses an excluded file.
   **Measure before placing rings/taps:** `node render.mjs measure assets/app/pay.png` → `stills/pay-grid.png` with a 50 px grid in screen coordinates (704×1526). Read the boxes off it and save them as `assets/app/pay.json` (`{"_width":704,"pay-button":{"x":40,"y":1224,"w":624,"h":118,"r":30}}`; `_width` = the width you measured in, scaled to 704 automatically).
3. **Write `scene.html`.** Read `examples/reminder.html` first and copy its structure, not its style. Time each beat by what it needs: a screen with reading 3–5 s, a tap 2–3 s, a payment ~2–3 s total.
4. **Lint:**
   - `node lint.mjs scene.html screens/*.html` — emojis, plain-text money, stray `*`, missing icons.js, excluded screenshots, `animation:… <delay> both` on a keyframe whose first frame is visible (use `forwards`, or it shows from t=0). Fix every ✖.
   - `node lint.mjs --overlap scene.html <dur>` — plays the scene, every 0.2 s checks captions, stickers, slam words, characters, notifications, tracker and the phone for overlaps and off-page. Fix every ✖ (move it, or change its timing).
5. **Check stills before the video:** pick one time inside every beat (`node render.mjs scene.html <dur> x.mp4 still 2.5 8 14`; add `--grid` to see screen coordinates on the phone), stack them with ffmpeg `hstack` into one contact sheet in the scratchpad, and look. Fix overlaps, off-screen text and misplaced rings.
5b. **Voice (only if asked):** write `<div class="vo" data-t="…">` lines → `node voice.mjs scene.html --estimate` (tell the user the cost) → `VOICE=<provider> node voice.mjs scene.html`. Fix any ⚠ (line runs into the next). See `references/voice.md`.
6. **Render + sound:**
   - `node render.mjs scene.html <dur> silent.mp4 video`
   - `LUFS=-14 node synth.mjs scene.html <dur> silent.mp4 final.mp4` (mixes `vo/voice.json` in if it exists; SFX duck under the voice)
   - Check with `ffprobe`: 1080×1920, both streams, right duration.
   - Check with `ebur128`: peak ≤ −3 dBFS.
7. **Send** the MP4 with a one-line caption. Delete the silent render and any wav. Keep `vo/` (cached clips) until the user is happy.

## Scene markup (times = absolute seconds)
- Scene: `<div class="scene app|lock" data-a="3.6" data-b="6.4">`
- Caption: `<div class="cap" data-t="3.7" data-step=".12">سطر / سطر *كلمة</div>`
  - `/` = new line, `*` = accent word. `<body class="kin">` = punchy captions.
- Sticker (premium — icon badge + text): `<div class="st glass|paper|brand|ok|r|y" data-t="7.3" style="--r:-4deg;top:1700px;right:60px"><i data-i="check"></i>تم الدفع</div>`
  - `glass` = frosted dark (default choice), `paper` = white card, `brand` = brand gradient, `ok`/`r`/`y` = success/alert/highlight.
  - Big icon stamp: `<div class="st big ok" …><i data-i="check"></i></div>` · Stat card: `<div class="st stat glass" …><small>نصيبك</small><span class="money" data-cur="SAR">32</span></div>`
  - One sticker style per video, max 2. Tilt ±2–5°, not more.
- Character: `<div class="guy owner|manager|tech l|r" data-mood="shock|happy|cool|relief" data-t="13.3" style="left:30px;top:1500px">فقاعة</div>`
- Phone: `<div class="stage"><div class="phone in|whip" data-t="3.6"><div class="screen"><div class="island"></div><div class="shot"><img src="assets/app/x.png"></div></div></div></div>`
  - Always wrap phones in `.stage` (scales to 0.84 so caption + stickers fit). The screen is 704×1526 in its own coordinates.
  - Wrap `.shot` in `.cam` for zoom or scroll. Zoom to a point: `<div class="cam" data-z="5.2,1.6,352,1280,7.4">` = at 5.2 s zoom ×1.6 towards screen point (352,1280), back out at 7.4 s.
- Ring: `<div class="hl" data-on="4.4" data-off="6" style="top:274px;height:106px">` · Tap: `<div class="tap" data-t="5.4" style="left:352px;top:326px">` — all in screen coordinates.
  - From measured boxes: `<div class="shot" data-boxes="assets/app/pay.json">` and `<div class="hl" data-box="pay-button" data-on="4.4">` / `<div class="tap" data-box="pay-button" data-t="5">` — size and position come from the JSON.
- Push banner (inside `.screen`): `<div class="notif" data-on="11.8" data-off="13.3"><div class="ic"><img src="assets/brand/icon.png"></div><div><b>عنوان</b><span>نص</span></div></div>`
- Pay sheet: `.paywrap` with `data-t`/`data-tap`/`data-ok` (see examples). Its pay button sits at screen y ≈ 1224–1342 — rings/taps on it go there, stickers stay clear of page y ≈ 1430–1530. · Confetti: `<div class="confetti" data-t="13" data-y="1150">`
- End card: `<div class="scene endc" data-t="25.4"><img class="logo" src="assets/brand/logo-dark-bg.png"><div class="line">…</div><div class="cta">…</div></div>`
- Voice line (hidden, spoken): `<div class="vo" data-t="0.3">تعبت من الطوابير؟</div>`
- Extra SFX: `<body data-sfx="buzz@0.2,riser@2.0">`. The rest is cued automatically: tap → click, sticker → pop, slam word → hit, notification → ding, payment ok → success, cut → whoosh.

**Energy kit** (for fast reels):
- Slam card: `<div class="scene slam" data-a="3" data-b="4.2"><div class="sw" data-t="3.05">ولا <em>طابور</em></div></div>` — huge word slams in with a hit. `.slam.alt` = accent background, `.sw.sm` = smaller, `<i data-i="…">` inside `.sw` = icon above the word.
- Flash cut: `<div class="flash" data-t="3"></div>` (white flash on a cut) · Shake: add `jolt` + `data-t` to any element.
- Progress tracker: `<div class="track" data-on="4.2" data-off="15"><div class="s" data-t="4.3"><i data-i="search"></i>اختر</div><div class="s" data-t="8">احجز</div><div class="s" data-t="11.5">ادفع</div></div>` (`.track.four` for four steps). Captions move to y 160 under it automatically.

**Layout** (page 1080×1920, phone inside `.stage`):
- Phone: page y 395–1707. 1 screen px = 0.84 page px → screen y `s` is at page y `395 + s × 0.84`.
- Captions: y ≈ 110 (automatic); ≈ 160 when a `.track` is on.
- Stickers and characters: from y 1745 down (or beside the phone, never on it). Never over the ring or the tap the viewer must see.
- Not sure? `--grid` on a still, or `lint --overlap`.

## High-energy reel (20–25 s)
When the user wants it punchy (ads, launches, "حماسي"):
1. **Hook with the problem (0–3 s):** one caption + a real or icon pain image, `buzz`/`riser` under it.
2. **Slam (≈3–4 s):** flash cut → `.slam` card with 1–2 words that flip the problem («ولا طابور»). Hit sound is automatic.
3. **Steps with a tracker (≈4–16 s):** `.track` on top, 3 (or 4) steps, one phone beat each with whip cuts, `cam data-z` zooms on the tap, ring + tap from measured boxes. Each step lights its `.s`.
4. **Punchline (≈16–20 s):** 3 short `.sw` lines on slam cards, ~1 s each (alternate `.slam` / `.slam.alt`).
5. **End card (≈20–24 s):** logo + one CTA.
Keep cuts ≤ 2 s after the hook. One `riser` max, before the main slam.

## Posts (4:5, 1080×1350)
For feed posts / carousels from the same brand and screens:
- `<body class="post">`, one `.scene` (no timing needed — everything shows in its final state). Same rules: real screens, no emojis, money spans, claims only from BRAND.md.
- `node lint.mjs --overlap post.html` — overlaps, off-page, and **empty space** (✖ if one empty area is > 25 % of the post — fill it or tighten).
- `node render.mjs post post.html post.jpg` → JPEG q95 (not PNG: some backgrounds came out blank). Look at it before sending.
- Carousel = `post-1.html`, `post-2.html` … same layout, one idea each.

## Idea mode (no app screens)
For an idea, a service, a channel, a tip, an offer — anything without screens. Read `examples/idea.html` first.
- Build from: kinetic captions, the icon set as big hero shapes, the logo, stat cards, money, and any photos/videos the user sent (`.shot` works with any image; `<video>` works too).
- Ask first for images, product photos, clips or a reference video. Use idea mode with only icons and type when the user has nothing to send, and say so.
- Same rules otherwise: hook in 1–2 s, one idea per beat, end card + one CTA, claims only from the user.

## Story mode (characters + dialogue)
For `story.md` files in narrative mode (skits, kids stories, drama, POV). Never ask the user to supply the dialogue or character pictures: the story has the dialogue, you draw the cast.
- **Cast:** one `.guy` per character with a fixed side (`l`/`r`) and look for the whole video; mood per line (`data-mood`). Need a new look → copy a character in `common.css` and change clothes/colours, same style.
- **Dialogue:** each line = a speech bubble on the speaker (`<div class="guy … " data-t="…">الكلام</div>`) timed from the scene's time range; ≤ 7 words per bubble, split longer lines over two bubbles.
- **Places:** a simple backdrop per scene from shapes, gradients and the icon set (kitchen = mug + window, office = laptop + lamp). Photos the user sent work as backdrops in `.shot`.
- **Image generation:** if this session has an image-generation tool connected, you may offer it for backdrops or a cover (say the cost if it shows one). Never required.
- **Voice:** dialogue reads best with a voice per character (`references/voice.md`, one voice id per speaker). No voice → bubbles + captions carry it.
- **Shots:** follow the story's «اللقطة» notes with `.cam` zooms (close-up = zoom ×1.6 on the face), whip cuts between places, a beat of silence before the punchline.
- End: the story's last line, then the end card only if the story has a CTA.

## Variety (pick one per video, say which)
Options:
- whip cuts + kinetic captions
- idea mode: icon hero + kinetic type
- progress tracker across the top
- split before/after
- lock-screen story told through notifications
- chat thread
- a counter ticking up
- a calendar flip
- a receipt printing
- two characters talking

Vary sticker colours, camera moves and caption placement too.

## Read for craft
- `references/masters-editing.md`: hooks, pacing, endings, App Store preview rules, Saudi audience. Run its checklist on every story.
- `references/sound-design.md`: one sound per meaning, restraint, loudness.
- `references/voice.md`: voice-over sources, cost per video, picking a voice, writing Arabic for TTS.
- `references/sources.md`: real CC0 SFX. Drop one in `assets/sfx/<cue>.ogg` to replace a synth cue.
