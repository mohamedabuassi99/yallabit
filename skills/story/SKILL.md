---
name: story
description: Turn an idea, feature or app flow into a finished short-video story for ANY project — angle, 3 hook options, beat-by-beat script (screen, on-screen text, voiceover, motion, sound), end card, post caption — in natural Saudi dialect (or English), checked against short-form rules. Also plans a series (a week or a season of stories). Use when the user asks for a video idea, script, hook, storyboard, سكربت, قصة فيديو, فكرة ريلز, "وش نسوي فيديو عن…", or before making a video with the reel skill.
---

# story

You write the story. The **reel** skill builds it. One file out: `story.md`, ready to hand to reel.

## 0. Know the project (automatic)
1. Read `.claude/brand/BRAND.md`. Not there → run **brand-scan** first.
2. Read the project's own notes BRAND.md lists under Sources (marketing, claims, video notes).
   - **The project wins on:** audience, allowed claims, words to avoid, CTA, dialect.
   - **This skill wins on:** hook, structure, pacing, wording craft.
3. Open the real app screens for the flow (or the code that draws them). A story about a screen you haven't seen is a guess.

If there's no project at all (a pure idea), skip 0 and say so in the file.

## 1. Ask, don't guess (one message)
A story built on guesses is a weak story. After step 0, list what you still don't know and ask for it **in one message**, short, numbered:
- **What** the video is about (feature / flow / idea) — if not clear from the request.
- **Who** it's for and **where** it goes (TikTok, Reels, Snap, Shorts, App Store preview).
- **Goal**: install, sign up, use a feature, follow, buy.
- **Material** you couldn't find: real screenshots or a screen recording of the flow, the logo, product photos, numbers you're allowed to say.
- **Taste**: «فيه فيديو أو حساب يعجبك أسلوبه؟ ارسل رابط أو ملف» — a reference beats a description.

Then wait. Use what they send (open images, sample frames of videos with `ffmpeg -i ref.mp4 -vf fps=1 ref-%02d.jpg`).
Only if the user says «كمّل» / "just do it", or can't answer: pick sensible defaults and write them at the top as **افتراضات**.

## 2. Find the angle
Write one sentence: **«[who] كان [pain]، وصار [payoff] بـ [the app's move]»**. If you can't, you don't have a story yet.
Then pick **one format** from `references/formats.md` that fits that sentence. Don't reuse the format of the project's last story (check `videos/` or past `story*.md`).

## 3. Hooks: write 3, pick 1
Use `references/hooks.md`. Three different hook types, each with:
- **on screen**: 3–5 words, readable muted
- **voice**: one spoken line, ≤ 2.5 s
- **frame 1**: what is moving
Pick the strongest and say why in one line. Write the **last line next**, then fill the middle.

## 4. Beats
5–8 beats, 20–40 s total (App Store preview: 15–30 s, no people, no logo intro). For each beat:

| # | وقت | الشاشة | على الشاشة | التعليق الصوتي | الحركة | الصوت |
|---|---|---|---|---|---|---|

- **وقت** in seconds as `a-b` (e.g. `0-3`). Beats touch, no gaps.
- **الشاشة**: a real screen (`assets/app/<name>.png`) or a non-app frame (lock screen, chat, end card).
- **على الشاشة** ≤ 7 words; use `/` for a line break and `*` before the accent word (same as reel).
  No emojis. Want an icon or a price? Put it in **الحركة** («ستيكر glass + أيقونة bell», «رقم 128 ريال») — reel draws real icons and the Riyal sign.
- **التعليق الصوتي** fits the time: ~2.5 Arabic words per second. Empty is fine; silence is a tool.
- **الحركة**: one device per beat (whip, zoom, tap, ring, sticker, counter, split…).
- **الصوت**: soft sound-effect cue only (click, pop, whoosh, ding, success). No music.
- Something changes on screen every 2–3 s. Show the payoff before the halfway mark.
- Last beat = end card: logo for dark background + **one** CTA from the project.

## 5. Words
Read `references/saudi-voice.md` and apply it to every line. In short: say it like you'd say it to a friend; one idea per line; verb first; product words stay in English if users say them that way; no hype words; no «في هذا الفيديو».
If the project sets another dialect or language, follow it.

## 6. Check, then fix
```bash
python3 "<this skill>/scripts/check_story.py" story.md
```
It checks: total length, gaps between beats, hook words, words per line, voiceover speed, hype words, stiff فصحى phrases, CTA count. Fix every ❌ and rerun. Then go through the checklist in `references/formats.md` (§ Checklist) yourself: things a script can't judge.

## 7. Output
Write `story.md` from `templates/story.md` in the project's video folder (or the scratchpad if there is none). Reply in 4 lines max:
1. The angle sentence.
2. The chosen hook (on-screen text).
3. Length and format.
4. «أبني الفيديو بـ reel؟»

## Series mode
When asked for "a week", "a series", "content plan", "ترتيب":
1. Write `series.md`: one row per story: # · angle sentence · format · hook (on screen) · goal · status.
2. No two neighbours share a format or a hook type. Mix: 1 pain→fix, 1 tutorial, 1 twist or myth, 1 before/after.
3. Order: the clearest payoff first (it's the one new people see), the deep tutorial later.
4. Write the full `story.md` only for the first one; the rest stay one row each until the user picks.

## Hard rules
- **Claims only from the project.** No invented numbers, customers, reviews, prices, "#1", "الأول في…", or "available on…" unless the project says it's true.
- **No real people's data** in any screen or line. Partial names, masked numbers.
- **No other brands' marks** unless the project is about them and allowed to.
- **Never copy a competitor's ad or a famous creator's exact line.** Take the technique, not the words.
