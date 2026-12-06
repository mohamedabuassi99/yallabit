---
name: reel
description: Make a finished vertical video (1080×1920 MP4) for ANY project in that project's own brand — its logo, colours, fonts and tone are picked up automatically from .claude/brand/BRAND.md (made by brand-scan) — with real app screens, short Saudi-dialect captions and soft sound effects, rendered locally from HTML scenes. Use when the user asks for a video, reel, TikTok/Snap/Shorts ad, promo or demo of a product or feature ("سوّ فيديو", "ريلز عن ميزة…", "إعلان سناب"), in Arabic or English.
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
| Style reference | — | «فيه فيديو يعجبك أسلوبه؟ ارسل الرابط أو الملف» |
| Numbers, prices, claims | BRAND.md → Claims | «فيه رقم أو سعر مسموح نعرضه؟» |
| CTA + where it goes | BRAND.md / story.md | «وش تبي الناس تسوي بالنهاية؟ وين بينزل الفيديو؟» |

- Screen recording sent → pull frames: `ffmpeg -i rec.mov -vf "fps=2,scale=704:-2" assets/app/rec-%03d.png`, pick the clean ones.
- Reference video sent → sample it (`ffmpeg -i ref.mp4 -vf fps=1 ref-%02d.jpg`), look, and copy its **pace and devices**, never its words, characters or look.
- No screens at all and the user has none → **idea mode** (§ Idea mode). Say so before you build.
- Only if the user says «كمّل» / "just do it": use what you have, write the gaps as **افتراضات** in your reply.

## 1. Hard rules
- **Real app only** (in app mode). Real screens: screenshots, Flutter golden or widget tests that write PNGs, or Playwright on the web app. No invented UI, no simulator recording. Mobile before web when both exist.
- **No real people's data.** Use partial names (`أبو نـ…`), masked phones, and `•••• 4242`. Mask in the data you render from, not with blur boxes.
- **Claims only from the project.** Only what BRAND.md or the project's notes allow. No invented numbers, customers, ratings, prices or "available on the App Store" unless the project says it's true.
- **No third-party brands.** Use a neutral payment sheet (lock icon + «الدفع الآمن»), not a real gateway's look.
- **No emojis** in captions, stickers, bubbles or mock screens. Use the icon set (`<i data-i="bell"></i>`, ~90 icons, `reelIcons.list`). Need one that isn't there → draw it in `toolkit/icons.js` in the same style (24 grid, 1.8 stroke, round). Real app screenshots stay as they are.
- **Money is never plain text.** `<span class="money" data-cur="SAR">128</span>` draws the official Riyal sign (U+20C1) to the left of the number, with grouping. `data-cur` = SAR AED KWD QAR BHD OMR JOD EGP USD EUR GBP…; `data-digits="ar"` for Arabic-Indic digits; `data-dec="2"` for halalas. Use the project's currency from BRAND.md; unknown → ask.
- **Sound = soft sound effects only, no music.**
- **1080×1920, 30 fps, H.264 + AAC, faststart.** 20–40 s usually. Make it longer only if the story needs it.
- **Never repeat a style.** Each video gets a different device (see Variety) and says which one.

## 2. Words (captions + voice)
- **Saudi white dialect**, like talking to a friend. Not فصحى news, not a literal translation. If you can't say a line out loud naturally, rewrite it.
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
3. **Write `scene.html`.** Read `examples/reminder.html` first and copy its structure, not its style. Time each beat by what it needs: a screen with reading 3–5 s, a tap 2–3 s, a payment ~2–3 s total.
4. **Lint:** `node lint.mjs scene.html screens/*.html` — emojis, plain-text money, stray `*`, missing icons.js. Fix every ✖.
5. **Check stills before the video:** pick one time inside every beat (`node render.mjs scene.html <dur> x.mp4 still 2.5 8 14`), stack them with ffmpeg `hstack` into one contact sheet in the scratchpad, and look. Fix overlaps, off-screen text and misplaced rings.
6. **Render + sound:**
   - `node render.mjs scene.html <dur> silent.mp4 video`
   - `LUFS=-14 node synth.mjs scene.html <dur> silent.mp4 final.mp4`
   - Check with `ffprobe`: 1080×1920, both streams, right duration.
   - Check with `ebur128`: peak ≤ −3 dBFS.
7. **Send** the MP4 with a one-line caption. Delete the silent render and any wav.

## Scene markup (times = absolute seconds)
- Scene: `<div class="scene app|lock" data-a="3.6" data-b="6.4">`
- Caption: `<div class="cap" data-t="3.7" data-step=".12">سطر / سطر *كلمة</div>`
  - `/` = new line, `*` = accent word. `<body class="kin">` = punchy captions.
- Sticker (premium — icon badge + text): `<div class="st glass|paper|brand|ok|r|y" data-t="7.3" style="--r:-4deg;top:1700px;right:60px"><i data-i="check"></i>تم الدفع</div>`
  - `glass` = frosted dark (default choice), `paper` = white card, `brand` = brand gradient, `ok`/`r`/`y` = success/alert/highlight.
  - Big icon stamp: `<div class="st big ok" …><i data-i="check"></i></div>` · Stat card: `<div class="st stat glass" …><small>نصيبك</small><span class="money" data-cur="SAR">32</span></div>`
  - One sticker style per video, max 2. Tilt ±2–5°, not more.
- Character: `<div class="guy owner|manager|tech l|r" data-mood="shock|happy|cool|relief" data-t="13.3" style="left:30px;top:1500px">فقاعة</div>`
- Phone: `<div class="phone in|whip" data-t="3.6"><div class="screen"><div class="island"></div><div class="shot"><img src="assets/app/x.png"></div></div></div>`
  - The screen is 704×1526. Wrap `.shot` in `.cam` for zoom or scroll.
- Ring: `<div class="hl" data-on="4.4" data-off="6" style="top:274px;height:106px">` · Tap: `<div class="tap" data-t="5.4" style="left:352px;top:326px">`
- Push banner (inside `.screen`): `<div class="notif" data-on="11.8" data-off="13.3"><div class="ic"><img src="assets/brand/icon.png"></div><div><b>عنوان</b><span>نص</span></div></div>`
- Pay sheet: `.paywrap` with `data-t`/`data-tap`/`data-ok` (see examples) · Confetti: `<div class="confetti" data-t="13" data-y="1150">`
- End card: `<div class="scene endc" data-t="25.4"><img class="logo" src="assets/brand/logo-dark-bg.png"><div class="line">…</div><div class="cta">…</div></div>`
- Extra SFX: `<body data-sfx="buzz@0.2,drip@0.85">`. The rest is cued automatically: tap → click, sticker → pop, notification → ding, payment ok → success, cut → whoosh.

**Layout:**
- The page is 1080×1920. The phone sits at top 470.
- Captions go at y ≈ 190–200.
- Stickers and characters go low (y 1450–1750). Never put them over the ring or the tap the viewer must see.

## Idea mode (no app screens)
For an idea, a service, a channel, a tip, an offer — anything without screens. Read `examples/idea.html` first.
- Build from: kinetic captions, the icon set as big hero shapes, the logo, stat cards, money, and any photos/videos the user sent (`.shot` works with any image; `<video>` works too).
- Ask first for images, product photos, clips or a reference video. Use idea mode with only icons and type when the user has nothing to send, and say so.
- Same rules otherwise: hook in 1–2 s, one idea per beat, end card + one CTA, claims only from the user.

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
- `references/sources.md`: real CC0 SFX. Drop one in `assets/sfx/<cue>.ogg` to replace a synth cue.
